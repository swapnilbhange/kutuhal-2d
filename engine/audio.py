"""audio.py - places library sounds, music and voice on a timeline and masters the result.
Levels: loudest effect -8 dBFS in the finished file; whole video -14 LUFS; true peak -1.5 dB."""
import re, subprocess, numpy as np, soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from soundlib import BEDS, FX, MOODS, SR, fx, hp, loop, lp, peak, song
def db(x): return 10 ** (x / 20)
def cosramp(n): return .5 - .5 * np.cos(np.pi * np.arange(n) / max(n, 1))
def limit(x, ceil_db, look=.006):
    """Smooth look-ahead limiter: the gain is already down before the peak arrives, so nothing clicks or distorts."""
    L = int(look * SR) | 1; c = db(ceil_db); g = np.minimum(1, c / np.maximum(np.abs(x).max(1), 1e-9))
    if g.min() >= 1: return x
    g = minimum_filter1d(g, 2 * L + 1); g = uniform_filter1d(uniform_filter1d(g, L), L); return x * g[:, None]
def to_peak(x, ceil_db):
    """limit() watches samples; the real wave can rise slightly between them. Trim the last fraction of a dB so the true peak holds."""
    return x * min(1, db(ceil_db) / max(peak(x), 1e-9))
def follow(v, attack=.06, release=.32):
    """0..1 'someone is speaking' curve that rises and falls gently."""
    n = 480; e = np.sqrt(np.add.reduceat(v ** 2, np.arange(0, len(v), n)) / n); on = np.clip(e / .03, 0, 1); y = np.zeros_like(on); s = 0
    for i, q in enumerate(on): k = 1 - np.exp(-.01 / (attack if q > s else release)); s += (q - s) * k; y[i] = s
    return np.interp(np.arange(len(v)), np.arange(len(y)) * n + n / 2, y)
def lufs(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
class Mix:
    def __init__(s, dur): s.dur, s.N = dur, int(dur * SR); s.X, s.B, s.M = (np.zeros((s.N, 2)) for _ in range(3)); s.log = []
    # ----- effects
    def add(s, name, t, level=1., pan=0., pitch=0.):
        """level 1 = full -8 dB. Use .3 to .6 for supporting sounds. pan -1 left .. 1 right. pitch in semitones."""
        assert 0 <= level <= 1, 'level goes from 0 to 1; 1 is already -8 dB'
        x = fx(name, float(pitch)) * level; x = x * [np.cos((max(pan, 0)) * np.pi / 2 * .8), np.cos((max(-pan, 0)) * np.pi / 2 * .8)]; i = int(t * SR)
        if i < 0: n = min(len(x), 480); x = x[-i:].copy(); n = min(n, len(x)); x[:n] *= cosramp(n)[:, None]; i = 0
        x = x[:max(0, s.N - i)]; s.X[i:i + len(x)] += x; s.log.append((round(t, 2), name, level))
    def scene(s, cuts, name='whoosh_soft', level=.7): [s.add(name, c - .12, level, (-1) ** i * .25) for i, c in enumerate(cuts)]
    def roll(s, a, b, n=20, level=.3, lo=-8, hi=8):  # counter running; never closer than 45 ms, fades in and out
        n = max(2, min(n, int((b - a) / .045)))
        for i in range(n): p = i / (n - 1); s.add('tick', a + (b - a) * p, level * (.55 + .45 * np.sin(np.pi * min(1, p + .15))), (i % 5 - 2) / 5, round(lo + (hi - lo) * p))
    def repeat(s, name, a, b, gap, level=.6):
        i = 0
        while a < b: s.add(name, a, level, (-1) ** i * .2); a += gap; i += 1
    def bed(s, name, a, b, level=1., fade=.8):       # ambience: about -30 dB RMS, always faded
        i, n = int(a * SR), min(int(b * SR), s.N) - int(a * SR); x = loop(name); x = np.tile(x, (n // len(x) + 1, 1))[:n] * level; k = min(int(fade * SR), n // 2); x[:k] *= cosramp(k)[:, None]; x[-k:] *= cosramp(k)[::-1][:, None]; s.B[i:i + n] += x
    # ----- music
    def music(s, mood='curious', quiet=(), start=0., end=None, fade=1.2):
        """quiet = [(a, b)] spans where the drums drop out gently."""
        m, d = song(mood); k = s.N // len(m) + 1; m, d = np.tile(m, (k, 1))[:s.N], np.tile(d, (k, 1))[:s.N]; t = np.arange(s.N) / SR; g = np.ones(s.N)
        for a, b in [(-9, start), *quiet, (s.dur - 2, s.dur + 9)]: g = np.minimum(g, 1 - np.clip((t - a + .25) / .25, 0, 1) * np.clip((b - t) / .25, 0, 1))
        e = s.dur if end is None else end; f = np.clip(t / .4, 0, 1) * np.clip((e - t) / fade, 0, 1); s.M += (m + d * g[:, None]) * (np.sin(np.pi / 2 * f) ** 2)[:, None]
    # ----- final mix
    def finish(s, voice_wav, out, sfx_db=-8., music_db=-25., target=-14.):
        v, sr = sf.read(voice_wav); assert sr == SR, 'voice must be 48 kHz'; v = v if v.ndim == 1 else v.mean(1); v = hp(np.pad(v, (0, max(0, s.N - len(v))))[:s.N], 75); v *= db(-17) / np.sqrt((v[np.abs(v) > .02] ** 2).mean())
        talk = follow(v)[:, None]; r = np.sqrt((s.M ** 2).mean()); M = s.M * (db(music_db) / r if r else 0) * (1 - .55 * talk); B = s.B * (1 - .3 * talk); base = v[:, None] + M
        fxbus = to_peak(limit(s.X + B, sfx_db - .06), sfx_db); k = min(int(.5 * SR), s.N); tail = np.ones(s.N); tail[-k:] = cosramp(k)[::-1]; g = 1.
        for _ in range(5):                            # raise or lower voice and music only: effects stay at -8 dB
            m = limit(base * g, -2.1) + fxbus; m = limit(m, -2.1) * tail[:, None]; sf.write(out + '.wav', m, SR, subtype='PCM_24'); off = target - lufs(out + '.wav')
            if abs(off) < .15: break
            g *= db(off)
        sf.write(out + '_effects.wav', fxbus * tail[:, None], SR, subtype='PCM_24')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.wav', '-c:a', 'aac', '-b:a', '256k', out + '.m4a'], check=True)
        e = 20 * np.log10(max(peak(s.X * 1.), 1e-9)); print(f'effects peak {20 * np.log10(max(peak(fxbus), 1e-9)):.2f} dBFS (before limiter {e:.2f}) | loudness {lufs(out + ".wav"):.1f} LUFS | true peak {20 * np.log10(peak(m)):.2f} dB | {len(s.log)} effects')
