"""Why does lightning come before thunder? Every on-screen number is listed in FACTS.md."""
from core import *
from characters import draw
V = Voice('voice.json'); DUR = V.dur; T = V.cuts()
SKY = gradient((.03, .05, .14), (.07, .10, .26), (.13, .17, .36))
WARM = gradient((.10, .04, .10), (.24, .10, .16), (.36, .18, .16))
HOME = gradient((.16, .12, .20), (.30, .22, .26), (.42, .32, .30))
RNG = np.random.default_rng(7)
RAIN = RNG.random((90, 3))                               # x, y, speed: a seeded table, never i*97
KINK = RNG.uniform(-1, 1, (4, 13))
MPS = 343                                                # speed of sound in air at 20 C
LEAD, KID = 'ganpat', 'kabir'

def base(bg=SKY, ground=(.10, .15, .20)):
    a, s, c = canvas(bg)
    c.rectangle(0, 1290, W, H); c.set_source_rgb(*ground); c.fill()
    return a, s, c
def end(a, s, c, t):
    captions(c, V, t); s.flush(); return a[..., :3]
def rain(c, t, al=.35):
    for x, y, v in RAIN:
        yy = (y * H + t * (900 + 500 * v)) % H
        line(c, x * W, yy, x * W - 8, yy + 38, 3, BLU, al * (.4 + .6 * v))
def cloud(c, x, y, k=1., col=(.34, .39, .52)):
    parts = ((-120, 10, 70), (-40, -30, 95), (60, -20, 85), (135, 15, 62))
    for grow, q in ((7, OUT), (0, col)):
        for dx, dy, r in parts: dot(c, x + dx * k, y + dy * k, r * k + grow, q)
        rr(c, x - 175 * k - grow, y + 5 * k - grow, 350 * k + 2 * grow, 70 * k + 2 * grow, 35 * k); c.set_source_rgb(*q); c.fill()
def bolt(c, x, y0, y1, u, seed=0, w=16):
    """A strike at u = 0: bright, then a slow fade that never goes fully dark."""
    if u < 0: return
    al = .35 + .65 * math.exp(-u * 3); n = KINK.shape[1]
    pts = [(x + KINK[seed][i] * 58 * (0 < i), y0 + (y1 - y0) * i / (n - 1)) for i in range(n)]
    for ww, col, a in ((w * 3.4, BLU, .22), (w, GOLD, 1), (w * .4, WHITE, 1)):
        c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND); c.new_path()
        for p in pts: c.line_to(*p)
        c.set_line_width(ww); c.set_source_rgba(*col, a * al); c.stroke()
def glow(c, u):                                          # one soft flash, not a strobe
    if u >= 0: c.set_source_rgba(.8, .9, 1, .32 * math.exp(-u * 4)); c.paint()

def hook(t):
    a, s, c = base(); u = t - V.at(0, 'lightning'); b = t - V.at(0, 'thunder')
    rain(c, t); cloud(c, 700, 600, 1.2); bolt(c, 720, 670, 1270, u); glow(c, u)
    mood = 'surprised' if u > 0 else 'smile'
    draw(c, LEAD, 300, 1300, 540, t, 'worried' if b > 0 else mood, 'point' if u > 0 else 'stand', look=.7)
    draw(c, KID, 880, 1300, 520, t + 1.3, 'surprised' if u > 0 else 'smile', 'cheeks' if b > 0 else 'stand', look=-.5)
    shade(c); heading(c, 'FLASH FIRST. WHY?', 'the boom always comes late', eo(t / .3))
    return end(a, s, c, t)
def heat(t):
    a, s, c = base(WARM, (.18, .10, .12)); u = t - T[1]
    k = ss(V.at(1, 'heat'), V.at(1, 'degrees'), t)
    bolt(c, 860, 480, 1280, t - V.at(1, 'flash'), 1, 22); glow(c, t - V.at(1, 'flash'))
    draw(c, 'driyer', 330, 1300, 480, t, 'surprised' if k > .9 else 'smile', 'point', look=.6, talk=abs(math.sin(t * 11)) * .6)
    shade(c); heading(c, 'HOW HOT?', 'air inside a lightning flash, at most', eo(u / .4))
    counter(c, 27800 * k, '°C', y=690, size=200)
    return end(a, s, c, t)
def sun(t):
    a, s, c = base(WARM, (.18, .10, .12)); u = t - T[2]; b = V.at(2, 'five')
    shade(c); heading(c, '5 TIMES THE SUN', "compared with the Sun's surface", eo(u / .4), GOLD)
    for i, (lab, val, frac, col, t0) in enumerate((('LIGHTNING', 'up to 27,800 °C', 1, GOLD, T[2]), ("SUN'S SURFACE", 'about 5,500 °C', 5500 / 27800, RED, b))):
        k = eo((t - t0) / .7); y = 620 + i * 270
        text(c, lab, 80, y - 24, 46, 'title', WHITE, k); rr(c, 80, y, max(24, 920 * frac * k), 70, 18); c.set_source_rgba(*col, 1 if k else 0); c.fill()
        text(c, val, 80, y + 122, 42, col=SUB, al=k)
    draw(c, 'driyer', 800, 1300, 400, t, 'surprised' if t > b else 'smile', 'present', look=-.6, flip=True)
    return end(a, s, c, t)
def expand(t):
    a, s, c = base(); u = t - T[3]; e = t - V.at(3, 'expands')
    for i in range(4):
        r = (e - i * .55) * 330
        if r > 0: c.new_path(); c.arc(540, 900, r, 0, 7); c.set_line_width(16); c.set_source_rgba(*BLU, max(0, .8 - r / 900)); c.stroke()
    bolt(c, 540, 480, 1290, u - .1, 2, 18)
    boom = t - V.at(3, 'booms')
    draw(c, KID, 200 + shake(boom), 1300, 480, t, 'surprised' if boom > 0 else 'smile', 'cheeks' if boom > 0 else 'stand', look=.8)
    draw(c, LEAD, 880 + shake(boom), 1300, 500, t + 1, 'grit' if boom > 0 else 'smile', 'hips', look=-.8)
    shade(c); heading(c, 'THE AIR BOOMS', 'hot air pushes outward very fast', eo(u / .4))
    return end(a, s, c, t)
def race(t):
    a, s, c = base(); u = t - T[4]; g = V.at(4, 'light'); snd = V.at(4, 'sound')
    shade(c); heading(c, 'LIGHT vs SOUND', 'a race over 1 km (not to scale)', eo(u / .4))
    for y, lab, col, p, note in ((690, 'LIGHT', GOLD, ss(g, g + .12, t), 'almost instant'), (930, 'SOUND', BLU, cl((t - snd) / (1000 / MPS)), 'about 3 seconds')):
        text(c, lab, 80, y - 62, 52, 'title', col); line(c, 100, y, 980, y, 12, (.24, .30, .48)); x = 100 + 880 * p
        line(c, 100, y, x, y, 12, col); dot(c, x, y, 34, OUT); dot(c, x, y, 27, col)
        text(c, note, 980, y - 62, 42, al=ss(.9, 1, p), anchor='r')
    line(c, 980, 630, 980, 990, 5, WHITE, .7, [14, 14]); text(c, '1 km', 980, 1040, 42, anchor='r')
    draw(c, KID, 300, 1300, 380, t, 'think' if t > snd else 'smile', 'think' if t > snd else 'point', look=.6)
    return end(a, s, c, t)
def count(t):
    a, s, c = base(); u = t - T[5]; t0, t1 = V.at(5, 'count'), V.at(5, 'two'); p = 6 * ss(t0, V.at(5, 'seconds'), t)
    rain(c, t); cloud(c, 800, 600, .8); bolt(c, 810, 660, 1000, t - V.at(5, 'flash'), 3, 12); glow(c, t - V.at(5, 'flash'))
    draw(c, LEAD, 300, 1300, 520, t, 'think' if t < t1 else 'smile', 'think' if t < t1 else 'present', look=.6)
    stopwatch(c, 770, 1120, 112, p / 60, f'{p:.0f} s')
    shade(c); heading(c, 'COUNT THE GAP', 'seconds ÷ 3 = kilometres, roughly', eo(u / .4))
    counter(c, 2, 'km away', y=650, size=170, al=eo((t - t1 + .1) / .3))
    return end(a, s, c, t)
def danger(t):
    a, s, c = base(); u = t - T[6]; h = t - V.at(6, 'close')
    rain(c, t); cloud(c, 760, 590, 1.2); bolt(c, 830, 660, 1280, h, 0); glow(c, h)
    draw(c, KID, 420, 1300, 640, t, 'worried' if h < 0 else 'surprised', 'cheeks', look=.6)
    shade(c); heading(c, 'HEAR IT? TOO CLOSE', 'counting does not make you safe', eo(u / .4), RED)
    return end(a, s, c, t)
def indoors(t):
    a, s, c = base(HOME, (.30, .20, .16)); u = t - T[7]; k = ss(V.at(7, 'thirty'), V.at(7, 'last'), t)
    box(c, 90, 540, 380, 400, 18, (.10, .14, .30), 8); c.save(); c.rectangle(98, 548, 364, 384); c.clip(); rain(c, t, .6); c.restore()
    line(c, 280, 545, 280, 935, 10, OUT); line(c, 95, 740, 465, 740, 10, OUT)
    stopwatch(c, 780, 640, 120, k * .5, f'{30 * k:.0f} min')
    draw(c, LEAD, 330, 1300, 480, t, 'smile', 'hips', look=.5); draw(c, KID, 780, 1300, 440, t + 1.1, 'smile', 'wave', look=-.4)
    shade(c); heading(c, 'GO INDOORS', '30 minutes after the last thunder', eo(u / .4), GRN)
    return end(a, s, c, t)
def ask(t):
    a, s, c = base(HOME, (.30, .20, .16)); u = t - T[8]
    draw(c, LEAD, 320, 1300, 540, t, 'laugh', 'present', look=.5); draw(c, KID, 770, 1300, 560, t + 1.1, 'think' if u < 1.2 else 'laugh', 'think' if u < 1.2 else 'cheer', look=-.4)
    shade(c); heading(c, 'YOUR LONGEST GAP?', 'how many seconds did you count?', eo(u / .3), GOLD)
    return end(a, s, c, t)
frame = timeline([hook, heat, sun, expand, race, count, danger, indoors, ask], T)
