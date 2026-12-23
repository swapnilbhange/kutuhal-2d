import sys, os, re, json, difflib, unicodedata
import numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro

H = os.path.expanduser(os.environ.get('NARR_HOME', '~/tts')) + '/'
A = H + 'sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
job = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
sample = '--sample' in sys.argv
os.makedirs(out, exist_ok=True)
tts = Kokoro(H + 'kokoro-v1.0.onnx', H + 'voices-v1.0.bin')
rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=A + 'encoder.int8.onnx', decoder=A + 'decoder.int8.onnx',
    joiner=A + 'joiner.int8.onnx', tokens=A + 'tokens.txt',
    model_type='nemo_transducer', num_threads=2)
IPA, SR = job.get('ipa', {}), 24000

def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return re.sub(r'[^a-z0-9]', '', s)

def phonemes(text):
    split = '(' + '|'.join(map(re.escape, IPA)) + ')' if IPA else '($^)'
    parts = []
    for p in re.split(split, text):
        if p in IPA:
            parts.append(IPA[p])
        elif re.search(r'\w', p):
            q = tts.tokenizer.phonemize(p.strip(), 'en-us').strip()
            lead = re.match(r'^\W+', p.strip())
            if lead and not q.startswith(lead.group().strip()):
                q = lead.group().strip() + ' ' + q
            parts.append(q)
        else:
            parts.append(p.strip())
    s = re.sub(r' ([,.:;?!…])', r'\1', ' '.join(x for x in parts if x))
    bad = set(s) - set(tts.tokenizer.vocab)
    if bad: sys.exit(f'unsupported phoneme symbols: {bad}')
    return s

def recognise(a):
    x = resample_poly(a, 2, 3)
    x = np.concatenate([np.zeros(4800), x, np.zeros(8000)]).astype(np.float32)
    st = rec.create_stream(); st.accept_waveform(16000, x); rec.decode_stream(st)
    r = st.result
    return r.text, list(r.tokens), [t - 0.3 for t in r.timestamps]

segs = job['segments']
if job.get('script') and not sample:
    want = open(job['script'], encoding='utf-8').read().split()
    if want != ' '.join(s['text'] for s in segs).split():
        sys.exit('segments do not match the script')

t = job.get('lead', 0.7); audio = [np.zeros(int(t * SR), np.float32)]
meta, speech = [], 0.0
for i, s in enumerate(segs):
    if sample and t > 10: break
    a, _ = tts.create(phonemes(s['text']), voice=job.get('voice', 'af_heart'),
                      speed=s.get('speed', job.get('speed', 0.85)),
                      is_phonemes=True, trim=True)
    a = a.astype(np.float32); f = int(0.008 * SR)
    a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    d = len(a) / SR
    heard, toks, times = recognise(a)
    # align script characters to recognised characters to time each word
    hc, ht = '', []
    for tk, tm in zip(toks, times):
        c = norm(tk); hc += c; ht += [tm] * len(c)
    words = []
    for w in s['text'].split():
        if norm(w): words.append([w])
        elif words: words[-1][0] += ' ' + w
    sc = ''.join(norm(w[0]) for w in words)
    known = {}
    for m in difflib.SequenceMatcher(None, sc, hc, autojunk=False).get_matching_blocks():
        for k in range(m.size): known[m.a + k] = ht[m.b + k]
    xs = sorted(known) or [0]
    ct = np.interp(range(len(sc)), xs, [known.get(x, 0) for x in xs])
    p, starts = 0, []
    for w in words:
        starts.append(t + min(max(float(ct[p]), 0), d)); p += len(norm(w[0]))
    wl = [{'w': w[0], 's': round(st, 3),
           'e': round(starts[j + 1] if j + 1 < len(starts) else t + d, 3)}
          for j, (w, st) in enumerate(zip(words, starts))]
    meta.append({'text': s['text'], 's': round(t, 3), 'e': round(t + d, 3),
                 'words': wl, 'heard': heard})
    audio.append(a); t += d; speech += d
    last = i == len(segs) - 1
    pause = job.get('tail', 4.0) if last else s.get('pause', 0.6)
    n = int(pause * SR); audio.append(np.zeros(n, np.float32)); t += n / SR

v = np.concatenate(audio); v *= 0.89 / np.abs(v).max()
name = 'sample' if sample else 'voice'
sf.write(f'{out}/{name}.wav', resample_poly(v, 2, 1), 48000, subtype='PCM_24')
json.dump({'duration': len(v) / SR, 'segments': meta},
          open(f'{out}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def ts(x):
    ms = int(round(x * 1000))
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

cues = []
for m in meta:                       # captions: up to about 62 characters each
    cur = []
    for w in m['words']:
        if cur and len(' '.join(x['w'] for x in cur + [w])) > 62:
            cues.append(cur); cur = []
        cur.append(w)
    first = next((i for i, c in enumerate(cues) if c[0]['s'] >= m['s'] - 0.001), None)
    if first is not None:            # no tiny orphan at the end of a sentence
        prev = cues[-1]
        while len(' '.join(x['w'] for x in cur)) < 16 and len(prev) > 1:
            cur.insert(0, prev.pop())
    cues.append(cur)
with open(f'{out}/{name}.srt', 'w', encoding='utf-8') as fh:
    for i, c in enumerate(cues):
        fh.write(f"{i+1}\n{ts(c[0]['s'])} --> {ts(c[-1]['e'])}\n"
                 f"{' '.join(x['w'] for x in c)}\n\n")

n = sum(len(m['text'].split()) for m in meta)
span = meta[-1]['e'] - meta[0]['s']
print(f'{len(v)/SR:.1f}s | {n/span*60:.0f} wpm with pauses | {n/speech*60:.0f} wpm speaking')
for m in meta:
    if norm(m['text']) != norm(m['heard']):
        print('CHECK', m['s'], '\n  script:', m['text'], '\n  heard: ', m['heard'])
