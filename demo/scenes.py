from core import *
from characters import draw
V = Voice('voice.json'); DUR = V.dur; T = V.cuts()
BG = gradient((.05, .09, .22), (.10, .16, .36), (.16, .24, .46))
def cup(c):                                  # drawn in the character's hand (rig units)
    box(c, -8, -12, 15, 13, 3, (.96, .92, .86), 1.6); [dot(c, -3 + i * 4, -16 - i * 3, 1.6, WHITE, .5) for i in range(3)]
def base(t): a, s, c = canvas(BG); c.rectangle(0, 1290, W, H); c.set_source_rgb(.14, .19, .34); c.fill(); return a, s, c
def end(a, s, c, t): captions(c, V, t); s.flush(); return a[..., :3]
def hook(t):
    a, s, c = base(t); hot = t > V.at(0, 'heat'); shade(c); heading(c, 'WHY DOES TEA COOL?', 'heat moves to somewhere colder', eo(t / .3))
    draw(c, 'ajoba', 330, 1300, 520, t, 'surprised' if hot else 'smile', 'hold', look=.6, held=cup); draw(c, {'base': 'tara', 'top_col': [.5, .8, .95]}, 760, 1300, 520, t, 'think', 'think', look=-.6); return end(a, s, c, t)
def fact(t):
    a, s, c = base(t); u = t - T[1]; shade(c); heading(c, 'STEAM TAKES THE HEAT', '', eo(u / .4), GOLD); k = ss(.2, 2.2, u)
    counter(c, 60 * k, 'seconds', y=690); bars(c, [('HOT', 1 - .6 * k, RED), ('WARM', .4 + .4 * k, GOLD)], 80, 740, 900, T[1], t); draw(c, 'driyer', 540, 1300, 370, t, 'smile', 'talk', talk=abs(math.sin(t * 11)) * .8); return end(a, s, c, t)
def ask(t):
    a, s, c = base(t); shade(c); heading(c, 'HOT OR COLD?', 'गरम की थंड? सांगा!', eo((t - T[2]) / .3)); draw(c, 'aaji', 330, 1300, 500, t, 'laugh', 'cheer'); draw(c, 'bolt', 760, 1300, 500, t, 'smile', 'wave'); return end(a, s, c, t)
frame = timeline([hook, fact, ask], T)
