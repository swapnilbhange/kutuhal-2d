"""core.py - canvas, easing, text, captions, reusable on-screen devices.
Rule: every frame is a pure function frame(t). No state is carried between frames."""
import json, math, os
from functools import lru_cache
import cairocffi as C, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = (.055, .08, .15)                       # the one outline colour used everywhere
WHITE, GOLD, GRN, RED, BLU, SUB = (1, 1, 1), (1, .83, .5), (.5, .95, .62), (1, .46, .38), (.62, .84, 1), (.9, .95, 1)
# ---------- maths
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, x):                             # smoothstep: fades, camera, counters
    x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3              # ease-out: things arriving
def pop(u): return 1 + .2 * math.exp(-u * 9) if u >= 0 else 0   # impact scale: 1.2 -> 1
def shake(u, a=16, f=70): return a * math.exp(-u * 6) * math.sin(u * f) if u > 0 else 0
def mix(a, b, k): return tuple(x * (1 - k) + y * k for x, y in zip(a, b))
def ik(ax, ay, bx, by, l1, l2, bend):        # two-bone limb: returns elbow or knee
    dx, dy = bx - ax, by - ay; d = min(math.hypot(dx, dy), l1 + l2 - .01); a = math.atan2(dy, dx)
    q = math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d + 1e-6), -1, 1))
    return ax + l1 * math.cos(a + bend * q), ay + l1 * math.sin(a + bend * q)
# ---------- voice timings
class Voice:
    def __init__(s, path):
        v = json.load(open(path, encoding='utf-8')); s.seg = v['segments']; s.dur = v['duration']
    def at(s, seg, word, n=0):               # start time of the n-th match of a word
        hit = [w['s'] for w in s.seg[seg]['words'] if w['w'].lower().strip('.,?!:;।') == word.lower()]
        if len(hit) <= n: raise KeyError(f'segment {seg} has no "{word}" #{n}')
        return hit[n]
    def cuts(s, lead=.28): return [0] + [m['s'] - lead for m in s.seg[1:]] + [s.dur]
# ---------- canvas
def canvas(bg):
    """BGR uint8 image -> (array, surface, cairo context). Read back with a[..., :3]."""
    a = np.empty((H, W, 4), np.uint8); a[..., :3] = bg; a[..., 3] = 255
    s = C.ImageSurface(C.FORMAT_RGB24, W, H, data=memoryview(a).cast('B')); return a, s, C.Context(s)
@lru_cache(32)
def gradient(top, mid, low, split=.6, end=H):
    k = np.clip(np.arange(H) / end, 0, 1)[:, None]; a, b, d = [np.array(q[::-1], np.float32) * 255 for q in (top, mid, low)]
    r = np.where(k < split, a + (b - a) * (k / split), b + (d - b) * ((k - split) / (1 - split)))
    n = (np.random.default_rng(1).random((H // 4, W // 4, 1)) - .5) * 2.4         # noise stops banding
    return np.clip(np.repeat(r[:, None], W, 1) + cv2.resize(n, (W, H))[..., None], 0, 255).astype(np.uint8)
def line(c, x0, y0, x1, y1, w, col, al=1, dash=None):
    c.set_line_width(w); c.set_line_cap(C.LINE_CAP_ROUND); c.set_dash(dash or [])
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgba(*col, al); c.stroke(); c.set_dash([])
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); p = math.pi; c.new_sub_path()
    c.arc(x + w - r, y + r, r, -p / 2, 0); c.arc(x + w - r, y + h - r, r, 0, p / 2)
    c.arc(x + r, y + h - r, r, p / 2, p); c.arc(x + r, y + r, r, p, 1.5 * p); c.close_path()
def ink(c, fill, w=6, al=1):                 # fill the current path, then outline it
    c.set_source_rgba(*fill, al); c.fill_preserve(); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND)
    c.set_source_rgba(*OUT, al); c.stroke()
def box(c, x, y, w, h, r, fill, lw=6, al=1): rr(c, x, y, w, h, r); ink(c, fill, lw, al)
def dot(c, x, y, r, col, al=1): c.new_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(*col, al); c.fill()
# ---------- text (Pillow + Raqm, so Hindi and Marathi are shaped correctly)
def is_deva(s): return any('\u0900' <= ch <= '\u097f' for ch in s)
@lru_cache(256)
def font(role, size, deva):
    f = {('title', 0): 'Title', ('body', 0): 'Body', ('title', 1): 'DevaTitle', ('body', 1): 'Deva'}[role, int(deva)]
    return ImageFont.truetype(f'{ROOT}/fonts/{f}.ttf', int(size), layout_engine=ImageFont.Layout.RAQM)
@lru_cache(600)
def _mask(s, role, size, stroke):
    f = font(role, size, is_deva(s)); p = stroke + 6; l, t, r, b = f.getbbox(s, anchor='ls', stroke_width=stroke)
    m = Image.new('L', (r - l + 2 * p, b - t + 2 * p)); ImageDraw.Draw(m).text((p - l, p - t), s, 255, f, 'ls', stroke_width=stroke)
    a = np.asarray(m); st = C.ImageSurface.format_stride_for_width(C.FORMAT_A8, a.shape[1])
    q = np.zeros((a.shape[0], st), np.uint8); q[:, :a.shape[1]] = a
    return C.ImageSurface(C.FORMAT_A8, a.shape[1], a.shape[0], data=memoryview(q).cast('B'), stride=st), l - p, t - p, q
def tw(s, size, role='body'): return font(role, size, is_deva(s)).getlength(s)
def text(c, s, x, y, size, role='body', col=WHITE, al=1, anchor='l', shadow=8, maxw=None):
    """Baseline text. maxw shrinks the size until it fits. Returns the drawn width."""
    if al <= 0 or not s: return 0
    size = int(size)
    while maxw and tw(s, size, role) > maxw and size > 12: size -= 2
    w = tw(s, size, role); x -= {'l': 0, 'c': w / 2, 'r': w}[anchor]
    if shadow:
        for k, a in ((1, .3), (.5, .45)):
            m, dx, dy, _ = _mask(s, role, size, max(1, int(shadow * k))); c.set_source_rgba(.01, .02, .05, a * al); c.mask_surface(m, x + dx, y + dy)
    m, dx, dy, _ = _mask(s, role, size, 0); c.set_source_rgba(*col, al); c.mask_surface(m, x + dx, y + dy); return w
def shade(c, top=620, k=.72, cap=1440):      # darken behind the title and the captions
    g = C.LinearGradient(0, 0, 0, top)
    for p, a in ((0, k), (.7, k * .72), (1, 0)): g.add_color_stop_rgba(p, .02, .04, .09, a)
    c.set_source(g); c.rectangle(0, 0, W, top); c.fill(); g = C.LinearGradient(0, cap - 145, 0, cap + 95)
    for p, a in ((0, 0), (.5, .62), (1, .45)): g.add_color_stop_rgba(p, .02, .04, .09, a)
    c.set_source(g); c.rectangle(0, cap - 145, W, H); c.fill()
def heading(c, big, small='', al=1, col=WHITE, size=140):
    text(c, big, 76, 370, size, 'title', col, al, shadow=9, maxw=928)
    if small: text(c, small, 80, 432, 44, 'body', SUB, al, maxw=900)
def captions(c, voice, t, y=1440, size=62, maxch=25):
    """Two to five words at a time. Spoken words are white, upcoming words grey."""
    for i, m in enumerate(voice.seg):
        end = min(m['e'] + .35, voice.seg[i + 1]['s'] - .05 if i + 1 < len(voice.seg) else 1e9)
        if not m['s'] - .05 <= t < end: continue
        groups, cur = [], []
        for w in m['words']:
            j = ' '.join(q['w'] for q in cur)
            if cur and (len(j + ' ' + w['w']) > maxch or (cur[-1]['w'][-1] in '.,?!।' and len(j) > 7)): groups.append(cur); cur = []
            cur.append(w)
        groups.append(cur)
        if len(groups) > 1 and len(groups[-1]) == 1 and len(groups[-2]) > 2 and groups[-2][-1]['w'][-1] not in '.,?!।': groups[-1].insert(0, groups[-2].pop())
        for k, g in enumerate(groups):
            a, b = g[0]['s'] - .05, groups[k + 1][0]['s'] - .05 if k + 1 < len(groups) else end + 1
            if a <= t < b:
                e = eo((t - a) / .14); ws = [tw(q['w'], size) for q in g]; x = W / 2 - (sum(ws) + 17 * (len(g) - 1)) / 2
                for q, wd in zip(g, ws): text(c, q['w'], x, y + 8 * (1 - e), size, 'body', WHITE if t >= q['s'] - .03 else (.72, .77, .87), e, shadow=11); x += wd + 17
# ---------- reusable devices
def counter(c, value, unit, x=76, y=640, size=190, col=GOLD, fmt='{:,.0f}', al=1):
    w = text(c, fmt.format(value), x, y, size, 'title', col, al, shadow=11); text(c, unit, x + w + 20, y - 6, 56, al=al)
def bars(c, rows, x, y, w, t0, t, h=52, gap=70):   # rows: (label, 0..1, colour)
    for i, (lab, v, col) in enumerate(rows):
        k = eo((t - t0 - i * .25) / .6); yy = y + i * gap; rr(c, x, yy, max(24, w * v * k), h, 16); c.set_source_rgba(*col, 1 if k else 0); c.fill()
        text(c, lab, x + 18, yy + h - 15, 36, 'title', OUT, k, shadow=0)
def arrow(c, x, y, L, col, th=15, al=1):
    d = 1 if L > 0 else -1; c.new_path()
    for px, py in ((0, -.5), (L - 30 * d, -.5), (L - 30 * d, -1.35), (L, 0), (L - 30 * d, 1.35), (L - 30 * d, .5), (0, .5)): c.line_to(x + px, y + py * th)
    c.close_path(); ink(c, col, 6, al)
def stopwatch(c, x, y, R, v, label):
    dot(c, x, y, R + 9, (.82, .87, .94)); rr(c, x - 13, y - R - 32, 26, 28, 5); c.fill(); dot(c, x, y, R, (.045, .07, .14))
    a = 2 * math.pi * v; c.new_path(); c.move_to(x, y); c.arc(x, y, R - 6, -math.pi / 2, a - math.pi / 2); c.close_path(); c.set_source_rgba(*GOLD, .45); c.fill()
    line(c, x, y, x + math.sin(a) * (R - 24), y - math.cos(a) * (R - 24), 7, GOLD); text(c, label, x, y + R + 62, 58, 'title', anchor='c')
def timeline(scenes, cuts, fade=.28):
    """scenes: list of f(t)->BGR image. Returns frame(t) with crossfades baked in."""
    def raw(t): return scenes[max(i for i in range(len(scenes)) if t >= cuts[i])](t)
    def frame(t):
        im = raw(t)
        for b in cuts[1:-1]:
            if b <= t < b + fade: k = ss(0, fade, t - b); im = cv2.addWeighted(raw(b - 1e-3), 1 - k, im, k, 0)
        return im
    return frame
