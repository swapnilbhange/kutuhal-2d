"""What if everyone on Earth jumped at once? Every on-screen number is listed in FACTS.md."""
from core import *
from characters import draw
V = Voice('voice.json'); DUR = V.dur; S = V.cuts()
T = S[:5] + S[8:]                                        # segments 4 to 7 (3, 2, 1, jump) share one scene
NIGHT = gradient((.02, .03, .10), (.06, .09, .25), (.12, .17, .38))
DUSK = gradient((.10, .09, .28), (.38, .22, .42), (.86, .48, .40), .45, 1000)
DEEP = gradient((.03, .07, .14), (.05, .16, .26), (.08, .24, .34))
HEAT = gradient((.12, .05, .12), (.27, .12, .20), (.40, .22, .22))
RNG = np.random.default_rng(11)
STARS, SEAT = RNG.random((80, 3)), RNG.random((400, 3))  # seeded tables: the same picture every time
SEA, LAND = (.20, .52, .86), (.42, .76, .42)
LEAD = 'meera'; EXPERT = {'base': 'driyer', 'prop': 'magnifier'}
CROWD = ['aarav', 'nandini', 'ganpat', 'kavita', 'rohan', 'tara', 'ajoba', 'chefsam', 'meera', 'kabir', 'aaji', 'driyer']
DAYLIGHT, GROUND = 1.0, (.27, .20, .30)
# ---------- the planet, with a face
SHAPES = [                                               # rough coastlines as (longitude, latitude)
    [(-6, 35), (10, 37), (20, 32), (32, 31), (37, 21), (43, 12), (51, 11), (40, -3), (40, -15), (35, -22), (31, -29), (19, -34), (12, -17), (9, 0), (5, 5), (-8, 5), (-17, 14), (-13, 27)],
    [(-9, 38), (0, 48), (8, 57), (12, 66), (28, 71), (60, 70), (100, 76), (140, 72), (140, 54), (122, 40), (121, 28), (108, 20), (106, 9), (100, 14), (103, 2), (98, 9), (94, 17), (88, 22), (80, 15), (77, 8), (73, 17), (70, 22), (60, 25), (56, 27), (48, 30), (57, 23), (55, 17), (44, 13), (35, 29), (36, 37), (27, 38), (23, 37), (12, 44), (3, 42)],
    [(44, -25), (47, -25), (50, -15), (49, -12), (44, -17)], [(80, 9), (82, 7), (80, 6)], [(95, 5), (106, -5), (104, -6), (98, 1)],
    [(114, -22), (122, -18), (131, -12), (137, -15), (142, -11), (150, -24), (150, -37), (138, -35), (130, -32), (115, -34)]]
def _project(lon, lat, lon0=70, lat0=-6):
    a, b, q = math.radians(lon - lon0), math.radians(lat), math.radians(lat0)
    z = math.sin(q) * math.sin(b) + math.cos(q) * math.cos(b) * math.cos(a); x = math.cos(b) * math.sin(a); y = math.cos(q) * math.sin(b) - math.sin(q) * math.cos(b) * math.cos(a)
    if z < 0: n = math.hypot(x, y); x, y = x / n * 1.02, y / n * 1.02
    return x, -y
COAST = [[_project(*p) for p in s] for s in SHAPES]
def earth(c, x, y, R, t, mood='smile', look=0., drop=0.):
    c.save(); c.translate(x, y); dot(c, 0, 0, R * 1.05, BLU, .16)
    c.new_path(); c.arc(0, 0, R, 0, 7); c.save(); c.clip(); c.set_source_rgb(*mix(SEA, OUT, .3)); c.paint(); dot(c, -R * .07, -R * .07, R * .97, SEA)
    for s in COAST:
        c.new_path(); [c.line_to(a * R, b * R) for a, b in s]; c.close_path(); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*LAND); c.fill_preserve(); c.set_line_width(R * .03); c.stroke_preserve(); c.set_line_width(R * .008); c.set_source_rgba(*OUT, .35); c.stroke()
    c.restore(); c.new_path(); c.arc(0, 0, R, 0, 7); c.set_line_width(8); c.set_source_rgb(*OUT); c.stroke()
    k = R / 100; c.scale(k, k); c.translate(0, drop); lx = look * 7; blink = (t * .29) % 1 > .965; o = .12 if blink else {'surprised': 1.25}.get(mood, 1)
    for d in (-1, 1):
        if mood == 'laugh': c.new_path(); c.arc(d * 21 + lx, 11, 9, math.pi + .25, -.25); c.set_line_width(4.4); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgb(*OUT); c.stroke()
        else: c.save(); c.translate(d * 21 + lx, 6); c.scale(1, o); c.new_path(); c.arc(0, 0, 11, 0, 7); c.restore(); ink(c, WHITE, 3); o > .5 and (dot(c, d * 21 + lx + look * 4, 7, 6, OUT), dot(c, d * 21 + lx + look * 4 - 2, 4.5, 2, WHITE))
        dot(c, d * 37 + lx, 23, 7, (1, .45, .42), .4)
        b = {'surprised': 6, 'worried': 3}.get(mood, 0); q = 4 if mood == 'worried' else 0; line(c, d * 13 + lx, -11 - b - q, d * 29 + lx, -11 - b + q, 3.4, OUT)
    c.new_path()
    if mood == 'surprised': c.arc(lx, 31, 7, 0, 7); ink(c, (.42, .10, .14), 3)
    elif mood == 'laugh': c.arc(lx, 24, 14, 0, math.pi); c.close_path(); ink(c, (.42, .10, .14), 3)
    elif mood == 'worried': c.arc(lx, 38, 11, math.pi + .5, -.5); c.set_line_width(3.6); c.set_source_rgb(*OUT); c.stroke()
    else: c.arc(lx, 21, 12, .4, math.pi - .4); c.set_line_width(3.6); c.set_source_rgb(*OUT); c.stroke()
    c.restore()
def stars(c, t):
    for x, y, v in STARS: dot(c, x * W, y * 1300, 1.5 + 2.5 * v, WHITE, .35 + .35 * math.sin(t * 2 + v * 40))
def on_globe(c, x, y, R, deg, who, px, t, mood='smile', pose='stand', up=0., look=0., talk=0.):
    """A character whose feet point at the centre of the planet. up = height above the ground."""
    c.save(); c.translate(x, y); c.rotate(math.radians(deg)); draw(c, who, 0, -R - up, px, t, mood, pose, look, talk); c.restore()
# ---------- a crowd made of small ready-drawn pictures
@lru_cache(200)
def sprite(who, mood, pose, px, ph):
    s = C.ImageSurface(C.FORMAT_ARGB32, int(px * 1.1), int(px * 1.4)); c = C.Context(s); draw(c, who, px * .55, px * 1.32, px, ph, mood, pose); s.flush(); return s
def stamp(c, who, x, y, px, mood='smile', pose='stand', ph=.4, al=1., big=240):
    k = px / big; c.save(); c.translate(x - big * .55 * k, y - big * 1.32 * k); c.scale(k, k); c.set_source_surface(sprite(who, mood, pose, big, ph), 0, 0); c.paint_with_alpha(al); c.restore()
def crowd(c, y0, y1, rows, t, up=0., fill=1., mood='smile', pose='stand', p0=70, p1=190):
    """Rows from far and small to near and large. fill 0..1 brings people in. up is measured in body heights."""
    n = 0
    for r in range(rows):
        q = r / max(1, rows - 1); y = y0 + (y1 - y0) * q ** 1.3; px = p0 + (p1 - p0) * q; gap = px * .47; m = int(W / gap) + 2
        for i in range(m):
            j = SEAT[(r * 29 + i) % 400]; x = (i - .5 + .5 * (r % 2)) * gap + (j[0] - .5) * gap * .3; k = eo((fill * 1.25 - j[1]) / .25); n += 1
            if k <= 0: continue
            lift = up * px * (.85 + .3 * j[2]); bob = math.sin(t * 2.2 + j[2] * 40) * px * .012
            if up: c.save(); c.translate(x, y); c.scale(1, .22); dot(c, 0, 0, px * .2, OUT, .35); c.restore()
            stamp(c, CROWD[int(j[2] * 997) % 12], x, y - lift + bob + (1 - k) * 60, px, mood, pose, .4 + .35 * (i % 3), k)
def field(bg=DUSK, ground=GROUND, y=880):
    a, s, c = canvas(bg); c.rectangle(0, y, W, H); c.set_source_rgb(*ground); c.fill(); line(c, 0, y, W, y, 7, OUT); return a, s, c
def gate(c, x, y, k=1.):                                 # a simple India Gate
    st, dk = (.90, .74, .54), (.70, .52, .40); c.save(); c.translate(x, y); c.scale(k, k)
    box(c, -130, -40, 260, 40, 4, dk); box(c, -112, -300, 224, 262, 4, st); c.rectangle(70, -297, 38, 256); c.set_source_rgb(*dk); c.fill()
    c.new_path(); c.move_to(-48, -38); c.line_to(-48, -205); c.arc(0, -205, 48, math.pi, 0); c.line_to(48, -38); c.close_path(); ink(c, (.45, .28, .42), 6)
    box(c, -130, -330, 260, 34, 4, st); box(c, -90, -368, 180, 40, 4, st); box(c, -58, -396, 116, 30, 4, dk); c.restore()
def end(a, s, c, t): captions(c, V, t); s.flush(); return a[..., :3]
def pill(c, s, x, y, size, col, al=1.):
    if al <= 0: return
    w = tw(s, size, 'title') + 60; rr(c, x - w / 2, y - size * .95, w, size * 1.3, 24); c.set_source_rgba(*col, al); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*OUT, al); c.stroke(); text(c, s, x, y, size, 'title', OUT, al, 'c', shadow=0)
def hop(u, d=.62): return 4 * (u / d) * (1 - u / d) if 0 < u < d else 0      # 0 -> 1 -> 0, the path of a real jump
# ---------- scenes
def hook(t):
    a, s, c = canvas(NIGHT); stars(c, t); j = t - V.at(0, 'jumped') + .1; m = t - V.at(0, 'move')
    y = 1500 + (12 * hop(j, .8) + shake(m, 22, 45)); up = 105 * hop(j, .8)
    earth(c, 540, y, 620, t, 'surprised' if j > .1 and m < 0 else 'worried' if m > 0 else 'smile', .5 * math.sin(t), 15)
    for i, (who, deg, px) in enumerate((('aarav', -35, 250), ('nandini', -23, 255), ('kabir', -11.5, 285), (LEAD, 0, 280), ('ganpat', 12, 265), ('tara', 23.5, 285), ('rohan', 35, 250))):
        on_globe(c, 540, y, 612, deg, who, px, t + i * .7, 'laugh' if 0 < j < 1.2 else 'surprised' if m > 0 else 'smile', 'cheer' if 0 < j < .9 else 'stand', up, talk=0)
    shade(c); heading(c, 'EVERYONE JUMPS?', 'would the planet move?', eo(t / .3)); return end(a, s, c, t)
def count(t):
    a, s, c = field(); u = t - T[1]; k = ss(T[1] + .2, V.at(1, 'billion') + .2, t)
    crowd(c, 900, 1420, 7, t, fill=.12 + .88 * k); shade(c); heading(c, 'HOW MANY OF US?', '', eo(u / .4))
    counter(c, 8.3 * k, 'billion', y=600, size=230, fmt='{:.1f}'); text(c, 'about 830 crore people', 80, 680, 48, col=SUB, al=ss(.9, 1, k)); return end(a, s, c, t)
def cancel(t):
    a, s, c = canvas(NIGHT); stars(c, t); u = t - T[2]; X, Y, R = 540, 880, 225; j = t - V.at(2, 'jump'); p = eo((t - V.at(2, 'pushes') + .1) / .4); z = ss(0, .5, t - V.at(2, 'cancel'))
    earth(c, X, Y, R, t, 'laugh' if z > .5 else 'smile'); up = 60 * hop(j, .8)
    for i in range(10):
        d = i * 36; on_globe(c, X, Y, R - 3, d, CROWD[i], 150, t + i * .5, 'laugh' if j > 0 else 'smile', 'cheer' if 0 < j < .85 else 'stand', up)
        if p > 0: c.save(); c.translate(X, Y); c.rotate(math.radians(d + 18 - 90)); arrow(c, R + 165, 0, -130 * p, mix(RED, GRN, z), 17, 1); c.restore()
    shade(c); heading(c, 'THE PUSHES CANCEL', 'people push from every side', eo(u / .4)); pill(c, 'TOTAL PUSH: ALMOST ZERO', 540, 1335, 58, GRN, z); return end(a, s, c, t)
def delhi(t):
    a, s, c = field(); u = t - T[3]; gate(c, 540, 885, .95); f = .06 + .94 * ss(V.at(3, 'one'), V.at(3, 'fit'), t); z = t - V.at(3, 'delhi') + .1
    crowd(c, 915, 1420, 7, t, fill=f); shade(c)
    heading(c, 'ALL IN ONE PLACE' if z < 0 else 'THE SIZE OF DELHI', 'everyone, shoulder to shoulder' if z < 0 else 'about 1,480 square kilometres', eo(u / .4) if z < 0 else eo(z / .3 + .3), WHITE if z < 0 else GOLD); return end(a, s, c, t)
def jump(t):
    J = V.at(7, 'jump') - .05; u = t - J; a, s, c = field(); up = 0
    if u > 0: up = .95 * eo(u / .55) + .03 * math.sin(u * 3)                     # slow motion: they hang in the air
    gate(c, 540, 885, .95); crowd(c, 915, 1230, 5, t, up * .8, mood='laugh' if u > 0 else 'smile', pose='cheer' if u > 0 else 'stand', p1=150)
    if u > 0:
        for i in range(26): r = SEAT[i]; x = r[0] * W; y = 620 + r[1] * 720; line(c, x, y, x, y + 90 * math.exp(-u * 2) + 10, 6, WHITE, .5 * math.exp(-u * 1.6))
    sq = 1 - .06 * ss(J - .35, J - .08, t) * (u < 0)                             # everyone bends before the jump
    for i, (who, x, px) in enumerate((('ganpat', 130, 400), (LEAD, 335, 430), ('kabir', 540, 440), ('driyer', 745, 420), ('aaji', 955, 420))):
        c.save(); c.translate(x, 1345); c.scale(1, .2); dot(c, 0, 0, 95 * (1 - .45 * min(1, up)), OUT, .45); c.restore()
        c.save(); c.translate(x, 1345); c.scale(1, sq); draw(c, who, 0, -up * (300 + 40 * (i % 2)), px, t + i * .6, 'laugh' if u > 0 else 'grit' if t > V.seg[6]['s'] else 'smile', 'cheer' if u > 0 else 'stand'); c.restore()
    shade(c, 720)
    if u > 0: text(c, 'JUMP!', 540, 480, int(260 * pop(u)), 'title', GOLD, 1, 'c', shadow=12); text(c, 'slow motion', 540, 550, 44, col=SUB, al=ss(.3, .6, u), anchor='c')
    else:
        for i, n in enumerate('321'):
            q = t - V.seg[4 + i]['s']; e = V.seg[5 + i]['s'] if i < 2 else J
            if 0 <= q and t < e: text(c, n, 540, 490, int(290 * pop(q)), 'title', GOLD, 1 - .3 * cl(q), 'c', shadow=14)
    return end(a, s, c, t)
def atom(t):
    a, s, c = canvas(DEEP); u = t - T[5]; b = V.at(8, 'but') - .1; k = ss(b, b + .5, t); m = eo((t - V.at(8, 'move')) / .4); z = eo((t - V.at(8, 'thousand')) / .4); f = 1 - k
    if f > 0:
        c.push_group(); yy = 870 + 34 * m; c.new_path(); c.arc(540, 870, 290, 0, 7); c.set_dash([18, 16]); c.set_line_width(6); c.set_source_rgba(*WHITE, .8 * m); c.stroke(); c.set_dash([])
        earth(c, 540, yy, 280, t, 'surprised' if m > 0 else 'smile'); c.save(); c.translate(900, 780); c.rotate(math.pi / 2); arrow(c, 0, 0, 40 + 130 * m, GOLD, 24, 1); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(f)
    if k > 0:
        c.push_group(); X, Y, R = 540, 800, 235
        g = C.RadialGradient(X, Y, 4, X, Y, R)
        for p, al in ((0, .95), (.35, .55), (.75, .22), (1, .10)): g.add_color_stop_rgba(p, *BLU, al)
        c.new_path(); c.arc(X, Y, R, 0, 7); c.set_source(g); c.fill_preserve(); c.set_line_width(5); c.set_source_rgba(*BLU, .8); c.set_dash([14, 12]); c.stroke(); c.set_dash([])
        for i in range(60): r, h, w = SEAT[i + 40]; q = R * .95 * r ** .8; g_ = h * 6.283 + t * (.5 + w); dot(c, X + q * math.cos(g_), Y + q * math.sin(g_), 5, WHITE, .55)
        dot(c, X, Y, 17, OUT); dot(c, X, Y, 12, RED); text(c, 'one atom, hugely magnified', X, 540, 42, col=SUB, anchor='c')
        for x0 in (X - R, X + R): line(c, x0, 1062, x0, 1102, 6, WHITE)
        line(c, X - R, 1082, X + R, 1082, 6, WHITE)
        if z > 0: text(c, "Earth's shift:", 80, 1190, 56, 'title', GOLD, z); text(c, 'too small to draw, even here', 80, 1250, 42, al=z)
        draw(c, EXPERT, 905, 1330, 400, t, 'surprised' if z > 0 else 'smile', 'point', look=-.7, flip=True); c.pop_group_to_source(); c.paint_with_alpha(k)
    shade(c); heading(c, 'EARTH MOVES!' if t < b else 'SMALLER THAN AN ATOM', 'shown much bigger than real' if t < b else 'over 1,000 times smaller', eo(u / .4), GOLD if t < b else WHITE); return end(a, s, c, t)
def heavy(t):
    a, s, c = canvas(HEAT); c.rectangle(0, 1300, W, H); c.set_source_rgb(.18, .10, .14); c.fill(); u = t - T[6]; k = eo((t - V.at(9, 'earth')) / .5); tr = V.at(9, 'trillion'); n = ss(V.at(9, 'more'), tr + .2, t)
    ang = -.17 * k * (1 + .06 * math.sin(t * 3)); X, Y = 540, 1130
    c.new_path(); c.move_to(X, Y); c.line_to(X - 85, 1300); c.line_to(X + 85, 1300); c.close_path(); ink(c, (.62, .66, .80), 8)
    c.save(); c.translate(X, Y); c.rotate(ang); box(c, -470, -14, 940, 28, 12, (.86, .60, .36), 7)
    earth(c, -290, -14 - 165 - (1 - k) * 1300, 165, t, 'smile', .6)
    for i, (who, x, px) in enumerate((('rohan', 150, 210), ('nandini', 235, 210), ('chefsam', 320, 215), ('kabir', 405, 215), ('tara', 195, 200), (LEAD, 285, 215), ('ajoba', 375, 205))): draw(c, who, x, -14 + (i > 3) * 6, px, t + i * .8, 'surprised' if k > .3 else 'smile', 'cheer' if k > .3 and i % 2 else 'stand', look=-.6)
    c.restore(); shade(c); heading(c, 'WHY SO LITTLE?', 'Earth is heavier than all of us by over', eo(u / .4))
    if n > 0: text(c, f'{round(10 * n):,} trillion ×' if n < 1 else '10,000,000,000,000 ×', 76, 590, 150, 'title', GOLD, 1, shadow=11, maxw=928); text(c, '10 trillion, or 10 lakh crore', 80, 665, 46, col=SUB, al=ss(.9, 1, n))
    return end(a, s, c, t)
def back(t):
    a, s, c = canvas(NIGHT); stars(c, t); u = t - T[7]; f = ss(V.at(10, 'fall'), V.at(10, 'drifts') + .5, t); gap = 1 - f; y = 1030 + 55 * gap
    line(c, 90, 780, 990, 780, 6, WHITE, .6, [18, 18]); earth(c, 540, y, 250, t, 'laugh' if gap < .05 else 'smile')
    for i, (who, d) in enumerate((('kabir', -30), (LEAD, 0), ('aarav', 30))): on_globe(c, 540, 1030, 247, d, who, 215, t + i, 'laugh' if gap < .05 else 'surprised', 'fall' if .05 < gap else 'cheer', 60 * gap)
    if .02 < f < .98:
        for x, y0, L in ((130, 610, 130), (950, 610, 130), (130, 990, -130), (950, 990, -130)): c.save(); c.translate(x, y0); c.rotate(math.pi / 2); arrow(c, 0, 0, L, GOLD if L > 0 else BLU, 22); c.restore()
    shade(c); heading(c, 'AND BACK AGAIN', 'gravity pulls us together (not to scale)', eo(u / .4)); pill(c, 'NET MOVE: ZERO', 540, 1345, 58, GRN, eo((t - V.at(10, 'too')) / .3)); return end(a, s, c, t)
def roar(t):
    a, s, c = field(); u = t - T[8]; L = V.at(11, 'land'); h = t - L; up = .5 * (1 - cl((t - L + .5) / .5) ** 2); q = shake(h, 20, 60); c.save(); c.translate(q * .4, q)
    gate(c, 540, 885, .95); crowd(c, 915, 1420, 7, t, up, mood='laugh' if h < 0 else 'surprised', pose='cheer' if h < 0 else 'stand')
    if h > 0:
        for i in range(34): r = SEAT[i + 100]; g = eo(h / 1.4); dot(c, r[0] * W, 960 + r[1] * 430 - 70 * g, 24 + 80 * g * r[2], (.90, .78, .70), .5 * math.exp(-h * 1.1))
        for i in range(6):
            r = (h - i * .32) * 520
            if r > 0: c.new_path(); c.arc(540, 1000, r, math.pi * 1.08, math.pi * 1.92); c.set_line_width(20); c.set_source_rgba(*GOLD, max(0, .75 - r / 1100)); c.stroke()
    c.restore(); draw(c, 'kabir', 540, 1390, 560, t, 'smile' if t < V.at(11, 'land') - .15 else 'grit', 'stand' if h < -.1 else 'cheeks')
    shade(c); heading(c, 'HEAR THAT?' if h < 0 else 'ONE GIANT ROAR', 'it would last many seconds', eo(u / .4), WHITE if h < 0 else GOLD); return end(a, s, c, t)
def car(c, x, y, col, auto=False):
    c.save(); c.translate(x, y); c.scale(1.05, 1.05)
    if auto:
        c.new_path(); c.move_to(-72, -18); c.line_to(-72, -112); c.curve_to(-60, -132, 30, -132, 44, -112); c.line_to(74, -60); c.line_to(80, -18); c.close_path(); ink(c, (.28, .62, .36), 6); c.new_path(); c.move_to(-72, -92); c.line_to(-72, -112); c.curve_to(-60, -132, 30, -132, 44, -112); c.line_to(54, -92); c.close_path(); ink(c, (.98, .82, .28), 6); box(c, -48, -86, 66, 40, 6, (.16, .22, .36), 5); wh = (-46, 56)
    else:
        c.new_path(); c.move_to(-64, -58); c.curve_to(-52, -112, -40, -112, -8, -112); c.curve_to(36, -112, 40, -100, 62, -58); c.close_path(); ink(c, mix(col, WHITE, .2), 6); c.new_path(); c.move_to(-46, -62); c.curve_to(-38, -98, -30, -98, -8, -98); c.curve_to(24, -98, 28, -90, 42, -62); c.close_path(); ink(c, (.66, .86, .98), 4); line(c, 0, -98, 0, -62, 5, OUT); box(c, -104, -64, 208, 48, 18, col, 6); dot(c, 96, -44, 8, (1, .95, .7)); dot(c, -97, -44, 7, RED); wh = (-60, 60)
    for w in wh: dot(c, w, -14, 21, OUT); dot(c, w, -14, 9, (.75, .78, .85))
    c.restore()
def home(t):
    a, s, c = canvas(DUSK); u = t - T[9]; cr = t - V.at(12, 'crash'); r = V.at(12, 'every') - .2; jam = t - V.at(12, 'jam')
    c.rectangle(0, 1010, W, H); c.set_source_rgb(.20, .22, .32); c.fill(); c.rectangle(0, 985, W, 34); c.set_source_rgb(.62, .60, .66); c.fill(); line(c, 0, 985, W, 985, 6, OUT); line(c, 0, 1019, W, 1019, 6, OUT)
    for x in range(-20, W, 150): line(c, x, 1185, x + 70, 1185, 8, WHITE, .5)
    draw(c, {'base': LEAD, 'prop': 'phone'}, 290, 1000, 470, t, 'worried' if cr > 0 else 'smile', 'hold', look=.7)
    pk = eo((t - V.at(12, 'mobile') + .15) / .35)
    if pk > 0:
        c.save(); c.translate(745, 750 + 90 * (1 - pk)); c.rotate(.05); box(c, -150, -235, 300, 460, 40, (.13, .16, .26), 9, pk); rr(c, -126, -196, 252, 380, 14); c.set_source_rgba(.24, .32, .54, pk); c.fill()
        for i in range(4):
            on = cr < 0 or cr < .12 * (3 - i); hh = 45 + i * 38; rr(c, -96 + i * 50, 40 - hh, 38, hh, 8); c.set_source_rgba(*(GRN if on else (.42, .46, .60)), pk); c.fill()
        if cr > .35: line(c, -80, -120, 80, 40, 24, OUT); line(c, 80, -120, -80, 40, 24, OUT); line(c, -80, -120, 80, 40, 14, RED); line(c, 80, -120, -80, 40, 14, RED); text(c, 'NO SIGNAL', 0, 132, 58, 'title', RED, 1, 'c', shadow=0)
        c.restore()
    cols = ((.92, .40, .36), (.36, .62, .90), (.96, .96, .98), (.98, .74, .24), (.62, .46, .78)); e = eo((t - r) / .9)
    if t < r: car(c, -150 + u * 620, 1160, cols[1]); car(c, -760 + u * 620, 1160, cols[0], True); car(c, -420 + u * 560, 1320, cols[3])
    for lane, y in enumerate((1160, 1320)):
        for i in range(6): x = 25 + i * 232 + lane * 100 - 1500 * (1 - e) - lane * 40; car(c, x + math.sin(t * 9 + i) * (1.2 if e > .98 else 0), y, cols[(i * 2 + lane) % 5], (i + lane) % 3 == 1)
    shade(c); heading(c, 'GETTING HOME?', 'that is the real trouble' if jam < 0 else 'a traffic jam like no other', eo(u / .4), WHITE if jam < 0 else RED); return end(a, s, c, t)
def ask(t):
    a, s, c = canvas(NIGHT); stars(c, t); u = t - T[10]; j = t - V.at(13, 'jumped') + .1; w = t - V.at(13, 'who'); y = 1530; n = hop(j, .8)
    earth(c, 540, y + 12 * n, 620, t, 'laugh' if j > 0 else 'smile', .4 * math.sin(t), 14)
    for i, (who, deg) in enumerate((('aarav', -31), ('aaji', -16), (LEAD, 0), ('kabir', 16), ('ganpat', 31))):
        g = who == 'kabir'; on_globe(c, 540, y, 612, deg, who, 335 if not g else 380, t + i * .7, 'wink' if w > .6 and who == LEAD else 'laugh' if j > 0 else 'smile', 'cheer' if 0 < j < .9 else 'point' if w > 0 and who == LEAD else 'wave' if w > .2 and i % 2 else 'stand', 95 * n, look=(-.5 if i > 2 else .5 if i < 2 else 0))
    shade(c); heading(c, 'NEXT TO YOU?', 'who would you jump with?', eo(u / .4), GOLD); return end(a, s, c, t)
frame = timeline([hook, count, cancel, delhi, jump, atom, heavy, back, roar, home, ask], T)
