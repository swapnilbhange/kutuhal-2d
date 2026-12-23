"""render.py - python3 render.py project_dir [still t1 t2 .. | sound | chunks 0 3 | all | check]
project_dir holds voice.json, voice.wav, scenes.py (frame(t), DUR) and sound.py (build(mix))."""
import importlib, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(sys.argv[1]); sys.path[:0] = [HERE, P]; os.chdir(P)
import cv2, numpy as np
K, FPS = 8, 30
def run(*a, **k): return subprocess.run([str(q) for q in a], check=True, **k)
def still(ts):                               # contact sheet of chosen moments
    import scenes as s
    f = []
    for t in ts: q = time.time(); f.append(s.frame(float(t))); print(t, 's drawn in', round(time.time() - q, 2))
    n = min(4, len(f)); f += [np.zeros_like(f[0])] * (-len(f) % n)
    cv2.imwrite('still.jpg', cv2.resize(np.vstack([np.hstack(f[i:i + n]) for i in range(0, len(f), n)]), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
def chunks(ids):                             # raw frames piped to ffmpeg; a chunk is renamed only when it is complete
    import scenes as s
    N = int(s.DUR * FPS); cut = [round(N * i / K) for i in range(K + 1)]
    for k in ids:
        p = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 c{k}.tmp.mp4'.split(), stdin=subprocess.PIPE)
        for i in range(cut[k], cut[k + 1]): p.stdin.write(cv2.cvtColor(s.frame(i / FPS), cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(f'c{k}.tmp.mp4', f'c{k}.mp4'); print('chunk', k, flush=True)
def sound():
    from audio import Mix; import scenes as s, sound as d
    m = Mix(s.DUR); d.build(m); m.finish('voice.wav', 'mix')
def join(out='final.mp4'):
    open('list.txt', 'w').write(''.join(f"file 'c{k}.mp4'\n" for k in range(K)))
    run('ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', 0, '-i', 'list.txt', '-i', 'mix.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', '-shortest', out)
def check(out='final.mp4'):
    run('ffmpeg', '-v', 'error', '-i', out, '-f', 'null', '-'); run('ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,nb_frames,duration', '-of', 'compact', out)
    e = subprocess.run(['ffmpeg', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(*[q.strip() for q in e.splitlines()[-14:] if 'I:' in q or 'Peak:' in q])
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout); run('ffmpeg', '-y', '-v', 'error', '-i', out, '-vf', f'fps=33/{d:.3f},scale=216:-1,tile=11x3', '-frames:v', 1, 'sheet.jpg')
if __name__ == '__main__':
    cmd = sys.argv[2] if len(sys.argv) > 2 else 'all'; a = sys.argv[3:]
    if cmd == 'still': still(a)
    if cmd == 'sound': sound()
    if cmd == 'chunks': chunks(map(int, a)); 
    if cmd == 'join': join()
    if cmd == 'check': check()
    if cmd == 'all':
        w = max(1, min(K, os.cpu_count() or 2)); ps = [subprocess.Popen([sys.executable, __file__, P, 'chunks', *map(str, range(i, K, w))]) for i in range(w)]; sound(); assert not any(p.wait() for p in ps); join(); check()
