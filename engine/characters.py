"""characters.py - one parametric 2D rig, a ready-made cast, and script-driven customising.
Units: 100 = the height of a standard adult. Feet sit at (x, y). px = height in pixels."""
import math, re
from dataclasses import dataclass, replace, fields
from core import *
SKINS = dict(fair=(.96, .79, .66), wheat=(.88, .67, .50), tan=(.80, .57, .42), brown=(.62, .41, .29), deep=(.42, .27, .20))
@dataclass(frozen=True)
class Character:
    name: str = 'Hero'
    skin: str = 'tan'            # fair wheat tan brown deep
    hair: str = 'short'          # short side curly spiky bald bun long ponytail pigtails braid bob
    hair_col: tuple = (.13, .10, .12)
    hat: str = ''                # turban cap chef hardhat topi crown
    top: str = 'tee'             # tee shirt hoodie kurta labcoat saree dress suit vest space
    top_col: tuple = (.98, .74, .24)
    accent: tuple = (.95, .42, .36)   # tie, border, pallu, badge, trim
    legs: str = 'jeans'          # jeans shorts skirt dhoti (saree and dress bring their own)
    legs_col: tuple = (.27, .40, .64)
    shoes: tuple = (.95, .96, .98)
    height: float = 1.0          # .62 child, .8 teen, 1 adult
    head: float = 1.0            # 1.2 child
    girth: float = 1.0           # .9 slim, 1.2 heavy
    glasses: bool = False
    face_hair: str = ''          # moustache beard
    bindi: bool = False
    earrings: bool = False
    prop: str = ''               # cane book phone mic magnifier pointer flask ladle
    stoop: float = 0.            # .5 for elders
    kind: str = 'human'          # human robot
    def but(s, **k): return replace(s, **k)
DARK, GREY = (.13, .10, .12), (.80, .81, .84)
CAST = {c.name.lower(): c for c in [
    Character('Aarav'),
    Character('Meera', 'wheat', 'ponytail', top='tee', top_col=(.30, .72, .70), accent=(1, .85, .45), legs_col=(.30, .32, .50), girth=.92, earrings=True),
    Character('Kabir', 'tan', 'spiky', top='tee', top_col=(.95, .42, .36), accent=(1, .9, .6), legs='shorts', legs_col=(.25, .45, .62), height=.66, head=1.28, girth=1.0),
    Character('Tara', 'brown', 'pigtails', top='dress', top_col=(.98, .62, .72), accent=(1, .95, .85), height=.64, head=1.3, girth=.95),
    Character('Ajoba', 'wheat', 'bald', GREY, top='kurta', top_col=(.97, .95, .88), accent=(.85, .62, .30), legs='dhoti', legs_col=(.96, .95, .92), glasses=True, face_hair='moustache', prop='cane', stoop=.5, height=.94, shoes=(.45, .28, .20)),
    Character('Aaji', 'wheat', 'bun', GREY, top='saree', top_col=(.42, .62, .42), accent=(.92, .66, .28), glasses=True, bindi=True, earrings=True, stoop=.4, height=.88, shoes=(.45, .28, .20)),
    Character('Nandini', 'brown', 'braid', top='saree', top_col=(.62, .28, .52), accent=(.98, .78, .35), bindi=True, earrings=True, girth=.95, shoes=(.60, .40, .25)),
    Character('DrIyer', 'brown', 'bob', top='labcoat', top_col=(.96, .97, .99), accent=(.36, .66, .90), legs_col=(.28, .30, .40), glasses=True, girth=.92, prop='flask'),
    Character('Rohan', 'wheat', 'side', top='suit', top_col=(.24, .30, .46), accent=(.90, .34, .32), legs_col=(.20, .25, .38), shoes=(.25, .17, .14)),
    Character('Ganpat', 'brown', 'short', hat='turban', top='kurta', top_col=(.98, .96, .90), accent=(.96, .52, .20), legs='dhoti', legs_col=(.97, .96, .92), face_hair='moustache', shoes=(.45, .28, .20), girth=1.05),
    Character('Kavita', 'tan', 'side', hat='hardhat', top='vest', top_col=(.98, .55, .18), accent=(.98, .92, .40), legs_col=(.28, .34, .46), shoes=(.45, .33, .22)),
    Character('ChefSam', 'fair', 'curly', (.48, .28, .16), hat='chef', top='shirt', top_col=(.97, .97, .98), accent=(.90, .30, .28), legs_col=(.24, .26, .32), girth=1.2, face_hair='beard', prop='ladle'),
    Character('Astro', 'tan', 'short', top='space', top_col=(.94, .95, .98), accent=(1, .55, .35), legs_col=(.94, .95, .98), shoes=(.72, .76, .84), girth=1.12),
    Character('Bolt', top_col=(.62, .76, .90), accent=(.35, .92, .85), kind='robot', height=.86)]}
MOODS = 'smile laugh neutral surprised worried sad cry angry grit tired sleep yawn puff think wink'.split()
POSES = 'stand wave point present shrug think cheer hug cheeks hips walk run sit fall hold talk'.split()
def get(spec):
    """'meera' or {'base':'meera','top':'labcoat','glasses':true} -> Character"""
    if isinstance(spec, Character): return spec
    if isinstance(spec, str): return CAST[spec.lower()]
    k = dict(spec); base = CAST[k.pop('base', 'aarav').lower()]; ok = {f.name for f in fields(Character)}
    if set(k) - ok: raise ValueError(f'unknown character fields: {set(k) - ok}')
    return base.but(**{a: tuple(b) if isinstance(b, list) else b for a, b in k.items()})
ROLES = [('drIyer', 'scien|lab|experiment|chemi|physic|doctor|medical|virus|molecule'), ('astro', 'space|astronaut|planet|moon|mars|orbit|rocket'),
         ('bolt', r'\bai\b|robot|computer|algorithm|software|machine learning'), ('ganpat', 'farm|crop|village|harvest|monsoon|soil'),
         ('rohan', 'office|salary|bank|invest|money|business|boss|tax'), ('kavita', 'engineer|bridge|construct|build|factory'),
         ('chefsam', 'cook|food|kitchen|recipe|chef|restaurant'), ('ajoba', 'grandfather|grandpa|elder|old age|retire'), ('aaji', 'grandmother|grandma|tradition'),
         ('kabir', r'child|\bkid|\bboy|school|play'), ('tara', r'daughter|\bgirl|little'), ('nandini', 'festival|wedding|dance|mother|family'), ('meera', 'student|college|friend|woman|she ')]
def suggest(script, n=3):
    """Rank cast members by keyword hits in the script. Aarav is the fallback guide."""
    s = script.lower(); hit = sorted(((len(re.findall(p, s)), a.lower()) for a, p in ROLES), reverse=True)
    return ([a for k, a in hit if k][:n] or ['aarav'])
# ---------- drawing
def limb(c, p, w, a, b):
    c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND)
    for ww, col, o in ((w + 3.2, OUT, 0), (w, b, 0), (w * .62, a, -w * .14)):
        c.new_path(); [c.line_to(x + o, y + o) for x, y in p]; c.set_line_width(ww); c.set_source_rgb(*col); c.stroke()
def blob(c, col, w=1.7): ink(c, col, w)
def draw(c, who, x, y, px, t, mood='smile', pose='stand', look=0., talk=0., flip=False, rot=0., tint=None, held=None):
    """look -1..1 turns the face; talk 0..1 opens the mouth; tint=((r,g,b),amount); held=function(c) drawn in the right hand."""
    q = get(who); s = px / 100
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    if rot: c.translate(0, -48); c.rotate(rot); c.translate(0, 48)
    (robot if q.kind == 'robot' else human)(c, q, t, mood, pose, look, talk, tint, held); c.restore()
def hands(pose, k, t):
    b = math.sin(t * 2) * .6
    return dict(stand=((-17, -42 + b), (17, -42 + b)), wave=((-17, -42), (28 + 3 * k, -95)), point=((-17, -42), (36, -74 + b)), present=((-17, -42), (33, -60 + b)),
        shrug=((-29, -64 + b), (29, -64 + b)), think=((-12, -50), (6, -79)), cheer=((-26, -100 + 3 * k), (26, -100 - 3 * k)), hug=((8, -58), (-8, -54)), cheeks=((-13, -84), (13, -84)),
        hips=((-14, -48), (14, -48)), walk=((-15 + 9 * k, -46), (15 + 9 * k, -46)), run=((-10 + 13 * k, -58), (10 + 13 * k, -58)), sit=((-11, -40), (11, -40)),
        fall=((-35, -92 + 5 * k), (35, -92 - 5 * k)), hold=((-17, -42), (22, -58 + b)), talk=((-22, -52 + 3 * math.sin(t * 5)), (25, -60 + 5 * math.sin(t * 4.1))))[pose]
def human(c, q, t, mood, pose, look, talk, tint, held):
    tc = (lambda col, a=1: mix(col, tint[0], tint[1] * a)) if tint else (lambda col, a=1: col)
    dk = lambda col, a=.30: mix(col, (.10, .07, .16), a)
    kh, g = q.height, q.girth; sk = tc(SKINS[q.skin]); sd = dk(sk, .28); hc = tc(q.hair_col, .5); top, acc, lg = tc(q.top_col, .4), tc(q.accent, .4), tc(q.legs_col, .4)
    rate = 11 if pose == 'run' else 7; k = math.sin(t * (rate if pose in ('walk', 'run') else 9)); br = math.sin(t * 2) * .5
    L = 42 * kh; hip = -L + (18 * kh if pose == 'sit' else 0); hop = abs(math.cos(t * rate)) * {'walk': 1.5, 'run': 5}.get(pose, 0) + (abs(math.sin(t * 8)) * 6 if pose == 'cheer' else 0)
    c.translate(0, -hop); U = 34 * kh; sh = hip - U + 6 * kh; hr = 14 * (kh ** .25) * q.head * .92; lean = q.stoop * 5; hx, hy = lean, hip - U - hr * .98 - br * .6 + q.stoop * 3
    robe = q.top in ('saree', 'dress') or q.legs == 'skirt'
    def longhair():                          # hair that hangs behind the body
        c.new_path()
        if q.hair in ('long', 'bob'):
            d = hr * (2.3 if q.hair == 'long' else 1.15); c.move_to(hx - hr * 1.08, hy - hr * .3); c.curve_to(hx - hr * 1.3, hy + d * .6, hx - hr * 1.1, hy + d, hx - hr * .6, hy + d); c.line_to(hx + hr * .6, hy + d); c.curve_to(hx + hr * 1.1, hy + d, hx + hr * 1.3, hy + d * .6, hx + hr * 1.08, hy - hr * .3); c.close_path(); blob(c, dk(hc, .15))
        if q.hair in ('ponytail', 'braid'):
            sw = 2 * math.sin(t * 2.2); c.move_to(hx - hr * .5, hy - hr * .6); c.curve_to(hx - hr * 2.0, hy - hr * .9, hx - hr * 1.9 + sw, hy + hr * 1.2, hx - hr * 1.35 + sw, hy + hr * (2.6 if q.hair == 'braid' else 1.5)); c.curve_to(hx - hr * 1.2, hy + hr * .7, hx - hr * 1.0, hy + hr * .2, hx - hr * .5, hy - hr * .1); c.close_path(); blob(c, hc)
            if q.hair == 'braid': dot(c, hx - hr * 1.35 + sw, hy + hr * 2.55, 2.6, acc)
        if q.hair == 'pigtails':
            for d in (-1, 1): c.save(); c.translate(hx + d * hr * 1.12, hy + hr * .15); c.rotate(d * (-.35 + .08 * math.sin(t * 3))); c.scale(.42, .85); c.new_path(); c.arc(0, 0, hr * .85, 0, 7); c.restore(); blob(c, hc); dot(c, hx + d * hr * .98, hy - hr * .42, 2.6, acc)
        if q.hair == 'bun': c.new_path(); c.arc(hx, hy - hr * 1.28, hr * .48, 0, 7); blob(c, hc)
    longhair()
    # legs: segments almost as long as the reach, so standing legs look straight
    for d in (-1, 1):
        fx, fy = d * 7.5 * g, -4
        if pose == 'walk': fx, fy = d * 4 + d * 9 * k, -4 - max(0, d * math.cos(t * rate)) * 6
        if pose == 'run': fx, fy = d * 3 + d * 14 * k, -5 - max(0, d * math.cos(t * rate)) * 14
        if pose == 'sit': fx = d * 9 * g
        if pose == 'fall': fx, fy = d * (15 + 3 * k * d), -7 - 8 * (d > 0) + 4 * math.sin(t * 7 + d)
        if pose == 'cheer': fx = d * 9 * g
        x0 = d * 5.5 * g; seg = L * .5 if pose == 'sit' else (abs(hip) - 7) / 2 * (1.12 if pose in ('walk', 'run', 'fall') else 1.012); kx, ky = ik(x0, hip, fx, fy - 3, seg, seg, -d); skinleg = q.legs == 'shorts' or q.top == 'dress'; w = 11.5 * g * (.85 if kh < .8 else 1)
        limb(c, [(x0, hip), (kx, ky), (fx, fy - 4)], w * (.72 if skinleg else 1.2 if q.legs == 'dhoti' else 1), sk if skinleg else lg, sd if skinleg else dk(lg))
        if q.legs == 'shorts': limb(c, [(x0, hip), (x0 + (kx - x0) * .8, hip + (ky - hip) * .8)], w * 1.1, lg, dk(lg))
        rr(c, fx - 7, fy - 4.5, 16, 8.5, 3.8); blob(c, tc(q.shoes, .4), 1.6)
    R, Lh = hands(pose, k, t)[1], hands(pose, k, t)[0]; sleeve = {'tee': .55, 'dress': .45, 'saree': .5, 'vest': .5}.get(q.top, 1.0); pt = {}
    def arm(d, hand):
        ax, ay = d * 11.5 * g, sh + 1; hx_, hy_ = hand[0] * (g if abs(hand[0]) < 20 else 1) * (.8 + .2 * kh), (hand[1] + 76) * kh + hip - U + 0; hx_ += lean * .5
        a = 14.5 * kh * (1.0 if kh > .8 else 1.05); bend = (-1 if pose in ('hips', 'run') else 1) * d; ex, ey = ik(ax, ay, hx_, hy_, a, a, bend); m = math.hypot(hx_ - ax, hy_ - ay); f = min(1, 2 * a / (m + 1e-6)); hx_, hy_ = ax + (hx_ - ax) * f, ay + (hy_ - ay) * f
        w = 7.4 * (.85 if kh < .8 else 1); st = tc(q.accent, .4) if q.top == 'saree' else ((.32, .36, .50) if q.top == 'vest' else top)
        limb(c, [(ax, ay), (ex, ey), (hx_, hy_)], w, sk, sd)
        if sleeve >= 1: limb(c, [(ax, ay), (ex, ey), (ex + (hx_ - ex) * .72, ey + (hy_ - ey) * .72)], w * 1.3, st, dk(st))
        else: limb(c, [(ax, ay), (ax + (ex - ax) * sleeve * 1.25, ay + (ey - ay) * sleeve * 1.25)], w * 1.35, st, dk(st))
        dot(c, hx_, hy_, 5.1, OUT); dot(c, hx_, hy_, 4.1, tc((.98, .98, 1)) if q.top == 'space' else sk); pt[d] = (hx_, hy_)
    front = pose in ('cheeks', 'hug', 'think')
    if not front: arm(-1, Lh)
    # torso
    bw = 14 * g * (.9 if kh < .8 else 1); y0, y1 = sh - 5 * kh, hip + 3
    limb(c, [(lean * .6, sh), (lean, hy + hr * .8)], 8 * (.8 if kh < .8 else 1), sk, sd)
    if robe:
        hem = -9 if q.top == 'saree' or q.legs == 'skirt' else hip * .42; sway = 1.2 * math.sin(t * 2.4) + (3 * k if pose in ('walk', 'run') else 0); f = 1.45 if q.top == 'saree' else 1.75
        if pose != 'sit' or q.top == 'dress':
            c.new_path(); c.move_to(-bw * .8, hip - 6); c.curve_to(-bw * 1.1, hip + 8, -bw * f * .9, hem - 8, -bw * f + sway, hem); c.curve_to(-bw * .5, hem + 3, bw * .5, hem + 3, bw * f + sway, hem); c.curve_to(bw * f * .9, hem - 8, bw * 1.1, hip + 8, bw * .8, hip - 6); c.close_path(); base = lg if q.legs == 'skirt' and q.top not in ('saree', 'dress') else top; blob(c, base)
            c.new_path(); c.move_to(-bw * f + sway + 1, hem - 1.5); c.curve_to(-bw * .5, hem + 1.5, bw * .5, hem + 1.5, bw * f + sway - 1, hem - 1.5); c.set_line_width(3); c.set_source_rgb(*acc); c.stroke()
            if q.top == 'saree': [line(c, -4 + i * 4, hip + 4, -6 + i * 5 + sway, hem - 4, .9, dk(top), .8) for i in range(3)]
    elif q.top in ('kurta', 'labcoat'): y1 = hip + (15 if q.top == 'kurta' else 17) * kh
    body = acc if q.top == 'saree' else (.32, .36, .50) if q.top == 'vest' else top
    rr(c, -bw, y0 - br, 2 * bw, y1 - y0 + br, 8 * kh); c.save(); blob(c, dk(body)); rr(c, -bw, y0 - br, 2 * bw, y1 - y0 + br, 8 * kh); c.clip(); rr(c, -bw - 2, y0 - 2 - br, 2 * bw - 4, y1 - y0 - 1, 8); c.set_source_rgb(*body); c.fill()
    mid = (y0 + y1) / 2
    if q.top == 'tee': dot(c, 0, y0 + 17 * kh, 6 * kh, acc); dot(c, 0, y0 + 17 * kh, 3 * kh, mix(acc, WHITE, .7))
    if q.top in ('shirt', 'kurta', 'labcoat'):
        if q.top == 'labcoat': c.new_path(); c.move_to(-6, y0); c.line_to(6, y0); c.line_to(2.5, y1); c.line_to(-2.5, y1); c.close_path(); c.set_source_rgb(*acc); c.fill(); rr(c, 5, y0 + 13, 7, 8, 1.5); c.set_source_rgb(*dk(body, .15)); c.fill(); line(c, 8, y0 + 11, 8, y0 + 16, 1.4, RED)
        else: line(c, 0, y0 + 5, 0, y0 + (18 if q.top == 'kurta' else 60) * kh, 1, dk(body), .9); [dot(c, 0, y0 + 8 + i * 5.5 * kh, 1, acc) for i in range(3 if q.top == 'kurta' else 5)]
        if q.top == 'shirt': c.new_path(); c.move_to(-7, y0 - 1); c.line_to(0, y0 + 7); c.line_to(7, y0 - 1); c.close_path(); c.set_source_rgb(*acc); c.fill()
    if q.top == 'hoodie': c.new_path(); c.arc(0, y0, 9, 0, math.pi); c.set_source_rgb(*dk(body, .4)); c.fill(); [line(c, d * 3, y0 + 7, d * 3, y0 + 15, 1.2, WHITE) for d in (-1, 1)]; rr(c, -8, y1 - 14, 16, 9, 3); c.set_source_rgb(*dk(body, .18)); c.fill()
    if q.top == 'suit': c.new_path(); c.move_to(-7, y0); c.line_to(7, y0); c.line_to(0, y0 + 19); c.close_path(); c.set_source_rgb(.97, .97, .98); c.fill(); c.new_path(); [c.line_to(a, y0 + b) for a, b in ((-2, 2), (2, 2), (2.6, 13), (0, 17), (-2.6, 13))]; c.close_path(); c.set_source_rgb(*acc); c.fill(); dot(c, 0, y0 + 24, 1.2, WHITE)
    if q.top == 'vest': [(c.rectangle(d * bw * .62 - 4 * g - 2, y0, 8 * g + 4, 60), c.set_source_rgb(*top), c.fill(), c.rectangle(d * bw * .62 - 2, y0, 4, 60), c.set_source_rgb(*acc), c.fill()) for d in (-1, 1)]; c.rectangle(-bw, mid + 1, 2 * bw, 4); c.set_source_rgb(*acc); c.fill()
    if q.top == 'saree': c.new_path(); c.move_to(bw * .1, y0 - 2); c.line_to(bw * 1.1, y0 - 2); c.line_to(-bw * .1, y1 + 2); c.line_to(-bw * 1.2, y1 + 2); c.line_to(-bw * 1.2, y1 - 9); c.close_path(); c.set_source_rgb(*top); c.fill(); line(c, bw * .1, y0 - 2, -bw * 1.2, y1 - 9, 2, mix(acc, WHITE, .3))
    if q.top == 'dress': [dot(c, a, b, 1.5, acc) for a, b in ((-6, y0 + 9), (5, y0 + 13), (-2, y0 + 18), (7, y0 + 22))]
    if q.top == 'space': rr(c, -8, y0 + 7, 16, 10, 2.5); c.set_source_rgb(.22, .28, .40); c.fill(); [dot(c, -4 + i * 4, y0 + 12, 1.4, z) for i, z in enumerate((acc, GRN, RED))]; c.rectangle(-bw, y1 - 6, 2 * bw, 3); c.set_source_rgb(*acc); c.fill()
    c.restore(); rr(c, -bw, y0 - br, 2 * bw, y1 - y0 + br, 8 * kh); c.set_line_width(1.7); c.set_source_rgb(*OUT); c.stroke()
    if not front: arm(1, R)
    head(c, q, t, mood, hx, hy, hr, look, talk, sk, sd, hc, acc, tc)
    if front: arm(-1, Lh); arm(1, R)
    if held or q.prop:
        c.save(); c.translate(*pt[1]); held(c) if held else prop(c, q.prop, pt[1][1], t); c.restore(); dot(c, *pt[1], 3.6, sk)
def head(c, q, t, mood, hx, hy, hr, look, talk, sk, sd, hc, acc, tc):
    c.save(); c.translate(hx, hy); c.scale(hr / 14, hr / 14); lx = 3.2 * look; puff = 3 * (mood == 'puff')
    for d in (-1, 1): c.new_path(); c.arc(d * 13.2 - lx * .5, 1.5, 3.1, 0, 7); blob(c, sk, 1.5)
    if q.earrings: [dot(c, d * 13.4 - lx * .5, 6, 1.6, GOLD) for d in (-1, 1)]
    c.new_path(); c.move_to(-13, -5); c.curve_to(-13, -17, 13, -17, 13, -5); c.curve_to(13.5 + puff, 7, 9 + puff, 14, 0, 14); c.curve_to(-9 - puff, 14, -13.5 - puff, 7, -13, -5); c.close_path(); blob(c, sk)
    if q.face_hair == 'beard': c.new_path(); c.move_to(-12.8, 0); c.curve_to(-12, 11, -8, 15.5, 0, 15.5); c.curve_to(8, 15.5, 12, 11, 12.8, 0); c.curve_to(9, 6, 5, 3.6, lx, 3.6); c.curve_to(-5, 3.6, -9, 6, -12.8, 0); c.close_path(); blob(c, hc, 1.4)
    # hair
    c.new_path(); hs = q.hair
    if hs == 'bald': [(c.new_path(), c.arc(d * 12.2, -1.5, 3.6, 0, 7), blob(c, hc, 1.3)) for d in (-1, 1)]
    elif hs == 'curly': [(c.new_path(), c.arc(a, b, r + 1.2, 0, 7), c.set_source_rgb(*OUT), c.fill()) for a, b, r in CURL]; [dot(c, a, b, r, hc) for a, b, r in CURL]
    elif hs == 'spiky': c.move_to(-14, -2); [c.line_to(a, b) for a, b in ((-16, -12), (-11, -13), (-11, -21), (-5, -17), (-1, -24), (3, -17.5), (9, -22), (10, -14), (16, -13), (14, -2), (9, -8.5), (4, -7), (-1, -9.5), (-7, -7.5))]; c.close_path(); blob(c, hc, 1.5)
    else:
        part = {'side': 5, 'bob': 0, 'long': 0, 'braid': 0, 'bun': 0, 'ponytail': 4, 'pigtails': 0}.get(hs, -2); c.move_to(-14, 1); c.curve_to(-15.5, -10, -13, -18.5, 0, -18.5); c.curve_to(13, -18.5, 15.5, -10, 14, 1); c.curve_to(12.5, -6, 9, -9, part + 1, -11.5); c.curve_to(-6, -9, -12, -7, -14, 1); c.close_path(); blob(c, hc, 1.5)
        if hs in ('braid', 'bun', 'long') and q.bindi: line(c, 0, -17, 0, -12, 1, mix(hc, sk, .5))
    # brows: b raises both brows, a tilts them (positive = inner ends down = angry)
    b, a = dict(surprised=(3, 0), worried=(1.5, -1.6), sad=(1, -1.8), cry=(1, -2), angry=(-.6, 2), grit=(-.3, 1.4), think=(1.2, .5), laugh=(1.4, 0), puff=(1.2, 0), yawn=(1.6, 0)).get(mood, (0, 0))
    for d in (-1, 1): e = 1.8 if mood == 'think' and d > 0 else 0; line(c, d * 2.8 + lx, -5.6 - b - e + a, d * 8 + lx, -5.9 - b - e - a * .45, 1.6, hc if hs != 'bald' and hc != GREY else mix(hc, OUT, .35))
    blink = (t * .31 + len(q.name) * .17) % 1 > .965; op = dict(surprised=1.3, sleep=0, laugh=0, yawn=0, tired=.6, grit=.75, puff=1.1).get(mood, 1)
    for d in (-1, 1):
        ex = d * 5.2 + lx; o = 0 if blink or (mood == 'wink' and d > 0) else op
        if o < .1: c.new_path(); c.arc(ex, .8 if mood in ('laugh', 'wink') else -1.6, 2.7, *((math.pi + .3, -.3) if mood in ('laugh', 'wink') else (.3, math.pi - .3))); c.set_line_width(1.5); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgb(*OUT); c.stroke(); continue
        c.save(); c.translate(ex, -.5); c.scale(1, o); c.new_path(); c.arc(0, 0, 3, 0, 7); c.restore(); ink(c, WHITE, .8); dot(c, ex + look * 1.1, -.2 - (1 if mood == 'think' else 0), 1.6, (.09, .07, .1)); dot(c, ex + look * 1.1 - .5, -.9, .45, WHITE)
        if mood == 'tired': rr(c, ex - 3.3, -3.4, 6.6, 2.8, 1); c.set_source_rgb(*sk); c.fill(); line(c, ex - 3.3, -.6, ex + 3.3, -.6, 1, OUT); c.new_path(); c.arc(ex, 2, 3.4, .4, math.pi - .4); c.set_line_width(1.3); c.set_source_rgba(.36, .2, .4, .6); c.stroke()
        if mood == 'cry': p = (t * 1.1 + (d > 0) * .5) % 1; dot(c, ex + d, 4 + p * 9, 1.8, (.45, .78, 1), 1 - p * .6)
    if q.bindi: dot(c, lx, -6.4, 1.3, (.82, .12, .16))
    if q.glasses: [(c.new_path(), c.arc(d * 5.2 + lx, -.3, 4.5, 0, 7), c.set_source_rgba(.7, .9, 1, .18), c.fill_preserve(), c.set_line_width(1.2), c.set_source_rgb(*OUT), c.stroke()) for d in (-1, 1)]; line(c, lx - .9, -.8, lx + .9, -.8, 1.2, OUT)
    c.new_path(); c.arc(lx * 1.25, 3.2, 1.3, .2, math.pi - .2); c.set_line_width(1); c.set_source_rgb(*sd); c.stroke()
    if q.face_hair == 'moustache': c.new_path(); c.move_to(lx, 4.4); c.curve_to(lx + 4, 3.6, lx + 7, 5.5, lx + 9, 4); c.curve_to(lx + 7, 8.6, lx + 3, 7.6, lx, 6.2); c.curve_to(lx - 3, 7.6, lx - 7, 8.6, lx - 9, 4); c.curve_to(lx - 7, 5.5, lx - 4, 3.6, lx, 4.4); blob(c, hc, .9)
    # mouth
    c.set_source_rgb(*OUT); c.set_line_width(1.5); c.set_line_cap(C.LINE_CAP_ROUND); c.new_path(); my = 9.2 if q.face_hair else 8; ro = dict(surprised=(3, 3.6), yawn=(4, 4.6), laugh=(5, 3.8), puff=(1.3, 1.3)).get(mood)
    if talk > .05: ro = (3.6 + .8 * math.sin(t * 9), .6 + 3.2 * talk)
    if ro: c.save(); c.translate(lx, my); c.scale(*ro); c.arc(0, 0, 1, 0, math.pi if mood == 'laugh' and talk <= .05 else 7); c.close_path(); c.restore(); ink(c, (.42, .10, .14), 1.3)
    elif mood == 'grit': box(c, lx - 5, my - 2.2, 10, 4.4, 1.6, WHITE, 1.2); [line(c, lx + d, my - 1.9, lx + d, my + 1.9, .8, OUT) for d in (-2.4, 0, 2.4)]
    elif mood in ('sad', 'cry', 'angry', 'worried'): c.arc(lx, my + 4, 4.2, math.pi + .5, 2 * math.pi - .5); c.stroke()
    elif mood in ('neutral', 'tired', 'think'): c.move_to(lx - 3.4, my + .6); c.curve_to(lx - 1, my - .4, lx + 1, my + .8, lx + 3.4, my - (1 if mood == 'think' else 0)); c.stroke()
    else: c.arc(lx, my - 3.2, 4.6, .4, math.pi - .4); c.stroke()
    if mood in ('smile', 'laugh', 'puff', 'wink') and q.face_hair != 'beard': [dot(c, d * 8.8 + lx * .6, 5, 2.3, (1, .42, .38), .22) for d in (-1, 1)]
    hat(c, q, acc, tc)
    if q.top == 'space': c.new_path(); c.arc(0, -1, 20, 0, 7); c.set_source_rgba(.72, .88, 1, .16); c.fill_preserve(); c.set_line_width(2.6); c.set_source_rgb(.86, .90, .97); c.stroke_preserve(); c.set_line_width(.9); c.set_source_rgb(*OUT); c.stroke(); c.new_path(); c.arc(0, -1, 16, 3.5, 4.3); c.set_line_width(2); c.set_source_rgba(1, 1, 1, .85); c.stroke()
    c.restore()
CURL = [(-12, -7, 5), (-9, -13, 5.5), (-3, -16.5, 5.5), (4, -16.5, 5.5), (10, -12.5, 5.5), (12.5, -6.5, 5), (0, -12, 6)]
def hat(c, q, acc, tc):
    h = q.hat
    if h == 'turban':
        c.new_path(); c.move_to(-15, -4); c.curve_to(-20, -22, -8, -27, 0, -26); c.curve_to(10, -27, 20, -20, 15, -4); c.curve_to(8, -10, -8, -10, -15, -4); c.close_path(); blob(c, acc)
        for i in range(3): c.new_path(); c.move_to(-15 + i * 2, -8 - i * 4); c.curve_to(-6, -15 - i * 4, 6, -12 - i * 4, 15 - i * 1.5, -17 - i * 2.4); c.set_line_width(1.1); c.set_source_rgb(*mix(acc, OUT, .35)); c.stroke()
    if h == 'topi': c.new_path(); c.move_to(-13.5, -8); c.line_to(-9, -20); c.line_to(11, -21); c.line_to(13.5, -8); c.close_path(); blob(c, (.98, .98, .96))
    if h in ('hardhat', 'cap'): co = (1, .82, .25) if h == 'hardhat' else acc; c.new_path(); c.arc(0, -7, 15, math.pi, 0); c.close_path(); blob(c, co); rr(c, -18 if h == 'hardhat' else -2, -9, 36 if h == 'hardhat' else 22, 4, 2); blob(c, mix(co, OUT, .12)); h == 'hardhat' and line(c, 0, -20.5, 0, -11, 3, mix(co, WHITE, .5))
    if h == 'chef': [(c.new_path(), c.arc(a, b, r, 0, 7), blob(c, (.98, .98, 1))) for a, b, r in ((-9, -24, 8), (9, -24, 8), (0, -28, 9))]; rr(c, -12.5, -22, 25, 13, 2); blob(c, (.98, .98, 1)); c.rectangle(-9, -27, 18, 8); c.set_source_rgb(.98, .98, 1); c.fill()
    if h == 'crown': c.new_path(); [c.line_to(a, b) for a, b in ((-12, -10), (-14, -24), (-6, -17), (0, -27), (6, -17), (14, -24), (12, -10))]; c.close_path(); blob(c, GOLD)
def prop(c, p, handy, t):                    # origin = the hand
    if p == 'cane': c.new_path(); c.move_to(1, -handy); c.line_to(1, -3); c.curve_to(1, -10, -9, -10, -8, -3); [(c.set_line_width(w), c.set_source_rgb(*q), c.stroke_preserve()) for w, q in ((5, OUT), (2.8, (.62, .40, .24)))]; c.new_path()
    if p == 'book': c.save(); c.rotate(-.15); box(c, -3, -13, 17, 20, 2, (.30, .52, .82), 1.6); line(c, 0, -12, 0, 6, 1.5, WHITE, .7); c.restore()
    if p == 'phone': box(c, -4, -13, 9, 16, 2, (.16, .19, .28), 1.5); c.rectangle(-2.5, -11, 6, 11); c.set_source_rgb(.5, .8, 1); c.fill()
    if p == 'mic': line(c, 0, 5, 0, -7, 4.6, OUT); line(c, 0, 5, 0, -7, 2.6, (.4, .45, .55)); c.new_path(); c.arc(0, -10, 4.4, 0, 7); blob(c, (.75, .78, .84), 1.5)
    if p == 'magnifier': line(c, 0, 4, 5, -7, 5, OUT); line(c, 0, 4, 5, -7, 2.8, (.62, .4, .24)); c.new_path(); c.arc(9, -15, 8.5, 0, 7); c.set_source_rgba(.75, .92, 1, .45); c.fill_preserve(); c.set_line_width(2.6); c.set_source_rgb(*OUT); c.stroke()
    if p == 'pointer': line(c, -2, 5, 20, -22, 3.4, OUT); line(c, -2, 5, 20, -22, 1.6, (.9, .72, .45))
    if p == 'flask': c.new_path(); [c.line_to(a, b) for a, b in ((-2.5, -17), (-2.5, -9), (-9, 3), (9, 3), (2.5, -9), (2.5, -17))]; c.close_path(); c.set_source_rgba(.85, .95, 1, .6); c.fill_preserve(); c.set_line_width(1.5); c.set_source_rgb(*OUT); c.stroke(); c.new_path(); [c.line_to(a, b) for a, b in ((-5.6, -3), (-8, 2), (8, 2), (5.6, -3))]; c.close_path(); c.set_source_rgb(*GRN); c.fill(); [dot(c, -2 + i * 3, -3 - ((t * 9 + i * 5) % 12), 1.2, GRN) for i in range(2)]
    if p == 'ladle': line(c, 0, 5, 3, -14, 4, OUT); line(c, 0, 5, 3, -14, 2, (.78, .81, .87)); c.new_path(); c.arc(4, -17, 5, -.2, math.pi - .2); c.close_path(); blob(c, (.78, .81, .87), 1.5)
def robot(c, q, t, mood, pose, look, talk, tint, held):
    a, g = q.top_col, q.accent; d_ = mix(a, OUT, .3); k = math.sin(t * 7); by = 1.5 * math.sin(t * 2.2); c.scale(q.height, q.height)
    for d in (-1, 1): fx = d * 9 + (d * 8 * k if pose in ('walk', 'run') else 0); limb(c, [(d * 8, -34), (fx, -8)], 6, (.55, .6, .7), (.4, .45, .55)); box(c, fx - 9, -9, 18, 9, 4, d_, 1.7)
    H2 = hands(pose, math.sin(t * 9), t)
    for d in (-1, 1): hx, hy = H2[d > 0]; ax, ay = d * 19, -62 + by; e = ik(ax, ay, hx * 1.2, hy, 17, 17, d); limb(c, [(ax, ay), e, (hx * 1.2, hy)], 5.5, (.55, .6, .7), (.4, .45, .55)); c.new_path(); c.arc(hx * 1.2, hy, 5, 0, 7); blob(c, d_)
    box(c, -19, -72 + by, 38, 40, 9, a, 1.8); box(c, -10, -63 + by, 20, 16, 4, (.12, .17, .28), 1.4); [line(c, -6 + i * 4, -50 + by, -6 + i * 4, -50 + by - 3 - 7 * abs(math.sin(t * 5 + i)), 2.2, g) for i in range(4)]
    limb(c, [(0, -72 + by), (0, -78 + by)], 6, (.55, .6, .7), (.4, .45, .55)); line(c, 0, -108 + by, 0, -115 + by, 2, OUT); dot(c, 0, -117 + by, 3.4, OUT); dot(c, 0, -117 + by, 2.4, mix(g, RED, .5 + .5 * math.sin(t * 6)))
    box(c, -23, -108 + by, 46, 32, 11, a, 1.8); box(c, -18, -103 + by, 36, 22, 7, (.10, .14, .24), 1.4); lx = 4 * look; o = dict(sleep=.1, laugh=.35, surprised=1.35, tired=.45).get(mood, 1) * (.1 if (t * .3) % 1 > .96 else 1)
    for d in (-1, 1): c.save(); c.translate(d * 8 + lx, -94 + by); c.rotate(d * {'angry': .35, 'sad': -.35, 'worried': -.25}.get(mood, 0)); c.scale(1, o); rr(c, -3.4, -4, 6.8, 8, 3); c.set_source_rgb(*g); c.fill(); c.restore()
    c.new_path(); up = mood in ('sad', 'worried', 'angry', 'cry')
    if talk > .05 or mood == 'surprised': h = 1.5 + 4 * max(talk, .5 * (mood == 'surprised')); rr(c, lx - 5, -86 + by - h / 2, 10, h, 1.5); c.set_source_rgb(*g); c.fill()
    else: c.arc(lx, (-82 if up else -89) + by, 5, *((math.pi + .5, -.5) if up else (.5, math.pi - .5))); c.set_line_width(1.8); c.set_source_rgb(*g); c.stroke()
    if held: c.save(); c.translate(H2[1][0] * 1.2, H2[1][1]); held(c); c.restore()
