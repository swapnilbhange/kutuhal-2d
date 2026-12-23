"""make_images.py - draws the character sheets, props sheet, stills and covers.
Run it after the voice is made: python make_images.py project_dir out_dir"""
import os, sys
R = os.path.dirname(os.path.abspath(__file__)); P, O = [os.path.abspath(p) for p in sys.argv[1:3]]
E = os.environ.get('ENGINE') or os.path.join(R, '..', '..', 'engine'); sys.path[:0] = [E, P]; os.chdir(P)
import cairocffi as C, cv2, numpy as np
import core
from core import *
import characters as ch, scenes as s
os.makedirs(O + '/stills', exist_ok=True); os.makedirs(O + '/characters', exist_ok=True)
def board(w, h, title, sub):
    a = np.zeros((h, w, 4), np.uint8); sf = C.ImageSurface(C.FORMAT_RGB24, w, h, data=memoryview(a).cast('B')); c = C.Context(sf)
    g = C.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, .05, .08, .20); g.add_color_stop_rgb(1, .13, .19, .40); c.set_source(g); c.paint()
    text(c, title, 60, 130, 110, 'title', GOLD); text(c, sub, 64, 190, 38, col=SUB); return a, sf, c
def save(a, sf, name): sf.flush(); cv2.imwrite(f'{O}/{name}', a[..., :3])
def cell(c, x, y, w, h, label, small=''):
    rr(c, x, y, w, h, 26); c.set_source_rgba(.62, .76, 1, .13); c.fill(); text(c, label, x + w / 2, y + h - (52 if small else 24), 44, 'title', anchor='c', shadow=4, maxw=w - 20)
    if small: text(c, small, x + w / 2, y + h - 18, 26, col=SUB, anchor='c', shadow=0, maxw=w - 16)
def grid(items, cols, cw, chh, title, sub, name, fn):
    rows = -(-len(items) // cols); a, sf, c = board(cols * (cw + 20) + 100, 230 + rows * (chh + 20) + 40, title, sub)
    for i, it in enumerate(items): fn(c, 60 + i % cols * (cw + 20), 230 + i // cols * (chh + 20), cw, chh, it)
    save(a, sf, name)
ROLE = dict(aarav='everyday guide', meera='everyday guide', kabir='curious boy', tara='curious girl', ajoba='grandfather', aaji='grandmother', nandini='festivals, family', driyer='scientist', rohan='office, money', ganpat='farmer', kavita='engineer', chefsam='chef', astro='astronaut', bolt='robot')
def one(c, x, y, w, h, n): cell(c, x, y, w, h, ch.CAST[n].name, ROLE[n]); ch.draw(c, n, x + w / 2, y + h - 110, 330, 1.5, 'smile', 'stand')
grid(list(ch.CAST), 7, 260, 520, 'THE CAST', 'Kutuhal 2D: 14 ready-made characters, all drawn by code', 'character-sheet.png', one)
def pose(c, x, y, w, h, n): cell(c, x, y, w, h, n); ch.draw(c, 'meera', x + w / 2, y + h - 90, 290, .5, 'smile', n)
grid(ch.POSES, 8, 260, 460, '16 POSES', 'Every character can use every pose', 'poses-sheet.png', pose)
def mood(c, x, y, w, h, n):
    cell(c, x, y, w, h, n); c.save(); c.rectangle(x, y, w, h - 70); c.clip(); ch.draw(c, 'aarav', x + w / 2, y + h + 475, 800, 1.5, n, 'stand'); c.restore()
grid(ch.MOODS, 5, 330, 400, '15 MOODS', 'Every character can use every mood', 'moods-sheet.png', mood)
used = [('meera', 'lead', 'cheer', 'laugh'), ('kabir', 'curious boy', 'cheeks', 'grit'), ('driyer', 'expert', 'point', 'surprised'), ('aaji', 'crowd', 'wave', 'smile'), ('ganpat', 'crowd', 'cheer', 'laugh'), ('aarav', 'crowd', 'fall', 'surprised'), ('nandini', 'crowd', 'cheer', 'laugh'), ('rohan', 'crowd', 'shrug', 'worried')]
a, sf, c = board(1940, 1560, 'WHO IS IN THIS VIDEO', 'What if everyone on Earth jumped at once?')
for i, m in enumerate(('smile', 'surprised', 'worried', 'laugh')): x = 60 + i * 460; cell(c, x, 230, 440, 520, 'Earth: ' + m); s.earth(c, x + 220, 450, 165, .4, m)
for i, (n, r, p, m) in enumerate(used): x = 60 + i * 230; cell(c, x, 780, 210, 480, ch.CAST[n].name, r); ch.draw(c, n, x + 105, 1150, 255, .5, m, p)
text(c, 'Aaji, Kabir, Meera and the others come from the built-in cast. Earth is drawn in scenes.py.', 64, 1330, 34, col=SUB); save(a[:1390].copy(), sf, 'video-cast-sheet.png')
a, sf, c = board(1640, 1130, 'PROPS IN THIS VIDEO', 'Drawn by code in scenes.py, free to reuse')
B = [(60 + (i % 4) * 385, 230 + (i // 4) * 430) for i in range(8)]
for (x, y), l in zip(B, ('Planet', 'India Gate', 'Car', 'Auto-rickshaw', 'Crowd', 'Push arrow', 'Label', 'Atom')): cell(c, x, y, 365, 410, l)
q = lambda i, dx, dy: (B[i][0] + dx, B[i][1] + dy)
s.earth(c, *q(0, 182, 175), 130, .4); s.gate(c, *q(1, 182, 325), .72); s.car(c, *q(2, 182, 240), (.92, .40, .36)); s.car(c, *q(3, 182, 240), None, True)
for r in range(3):
    for i in range(5): s.stamp(c, s.CROWD[(r * 5 + i) % 12], *q(4, 50 + i * 66, 190 + r * 65), 130)
arrow(c, *q(5, 90, 180), 190, RED, 24); s.pill(c, 'ALMOST ZERO', *q(6, 182, 200), 52, GRN)
X, Y = q(7, 182, 175); g = C.RadialGradient(X, Y, 4, X, Y, 130); [g.add_color_stop_rgba(p, *BLU, al) for p, al in ((0, .95), (.35, .55), (1, .1))]; c.new_path(); c.arc(X, Y, 130, 0, 7); c.set_source(g); c.fill(); dot(c, X, Y, 9, RED)
save(a, sf, 'props-sheet.png')
for n in ch.CAST:                                        # transparent pictures, ready for slides or thumbnails
    sf = C.ImageSurface(C.FORMAT_ARGB32, 800, 1100); ch.draw(C.Context(sf), n, 400, 1040, 800, 1.5, 'smile', 'wave'); sf.write_to_png(f'{O}/characters/{n}.png')
sf = C.ImageSurface(C.FORMAT_ARGB32, 900, 900); s.earth(C.Context(sf), 450, 450, 400, .4); sf.write_to_png(f'{O}/characters/earth.png')
V = s.V
for n, t in (('01-hook', 2.0), ('02-how-many', 6.4), ('03-pushes-cancel', 11.0), ('04-size-of-delhi', 17.9), ('05-jump', 24.2), ('06-atom', 29.6), ('07-heavy', 35.4), ('08-back-again', 39.6), ('09-roar', 44.0), ('10-getting-home', 51.7), ('11-question', 57.6)): cv2.imwrite(f'{O}/stills/{n}.jpg', s.frame(t), [1, 90])
def cover(w, h, name, R, X, Y, who, px, up, tx):          # planet with people jumping, and a title
    a = np.zeros((h, w, 4), np.uint8); sf = C.ImageSurface(C.FORMAT_RGB24, w, h, data=memoryview(a).cast('B')); c = C.Context(sf); a[..., :3] = cv2.resize(s.NIGHT[:1100], (w, h)); s.stars(c, 1)
    s.earth(c, X, Y, R, .4, 'surprised'); [s.on_globe(c, X, Y, R - 4, d, n, px, .3 + i, 'laugh', 'cheer', up) for i, (n, d) in enumerate(who)]
    tx(c); save(a, sf, name)
def tall(c): text(c, 'WHAT IF', 540, 400, 170, 'title', WHITE, 1, 'c', 12); text(c, 'EVERYONE JUMPED?', 540, 570, 170, 'title', GOLD, 1, 'c', 12, maxw=940)
cover(1080, 1920, 'cover-vertical.png', 440, 540, 1430, (('ganpat', -34), ('meera', -17), ('kabir', 0), ('aaji', 17), ('driyer', 34)), 270, 50, tall)
def wide(c): text(c, 'KUTUHAL 2D', 60, 230, 150, 'title', GOLD); text(c, 'Ask a question.', 64, 320, 54); text(c, 'Get a narrated 2D video.', 64, 390, 54); text(c, 'A plugin for Claude', 64, 560, 38, col=SUB)
cover(1280, 640, 'social-preview.png', 260, 990, 540, (('meera', -27), ('ganpat', -9), ('kabir', 9), ('aaji', 27)), 175, 30, wide)
