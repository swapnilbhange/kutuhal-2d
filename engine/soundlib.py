"""soundlib.py - an original sound library, synthesised from maths. No downloads, API keys, samples or credits.
fx(name) -> stereo effect that starts and ends at silence and peaks at exactly -8 dBFS.
loop(name) -> 12 s seamless ambience.  song(mood) -> (music, drums), seamless.
python3 soundlib.py out_dir exports everything as files with a catalog.json."""
import json, os, sys
from functools import lru_cache
import numpy as np
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
SR, PEAK_DB, P2 = 48000, -8.0, 2 * np.pi
def _f(x, f, k, o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return _f(x, f, 'low', o)
def hp(x, f, o=2): return _f(x, f, 'high', o)
def bp(x, a, b, o=2): return _f(x, [a, b], 'band', o)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def sw(f): return np.sin(P2 * np.cumsum(f) / SR)                  # sine that follows a pitch curve
def peak(x): return max(np.abs(x).max(), np.abs(resample_poly(x, 4, 1, axis=0)).max())     # true peak
class R:                                                          # repeatable noise per sound
    def __init__(s, name): s.r = np.random.default_rng(sum(ord(c) * 31 ** i for i, c in enumerate(name)) % 2 ** 32)
    def n(s, d): return s.r.normal(size=int(d * SR))
def bell(f, d, parts, damp): u = T(d); return sum(a * np.sin(P2 * f * k * u) * np.exp(-u * damp * (1 + .35 * (k - 1))) for k, a in parts)
def pluck(f, d, r, bright=.5, damp=.996):                         # Karplus-Strong string
    n = int(SR / f); b = lp(r.r.normal(size=n * 2), 900 + 7000 * bright)[n:]; out = np.empty(int(d * SR)); i = 0
    while i < len(out): m = min(n, len(out) - i); out[i:i + m] = b[:m]; i += n; b = damp * (.5 * b + .5 * np.roll(b, 1))
    return out
def grains(r, d, rate, f):                                        # many tiny events: fire, rain, bells
    out = np.zeros(int(d * SR) + SR)
    for t in np.cumsum(r.r.exponential(1 / rate, int(d * rate * 2) + 4)):
        if t < d: g = f(); i = int(t * SR); out[i:i + len(g)] += g[:len(out) - i]
    return out[:int(d * SR)]
def spray(r, d, rate, lo, hi, dec=.004, sig=1.1):                 # thousands of tiny splashes or crackles with uneven loudness
    n = int(d * SR); k = r.r.poisson(rate * d); z = np.zeros(n); np.add.at(z, r.r.integers(0, n, k), r.r.choice([-1, 1], k) * np.exp(r.r.normal(0, sig, k))); m = int(dec * 8 * SR); return bp(fftconvolve(z, np.exp(-np.arange(m) / (dec * SR)))[:n], lo, hi)
def blips(r, d, rate, lo, hi):                                    # water: many small bubbles of different sizes
    def one(): f = np.exp(r.r.uniform(np.log(lo), np.log(hi))); l = 14 / f + .01; u = T(l); return sw(f * (1 + .35 * u / l)) * np.exp(-u * 4.5 / l) * np.minimum(1, u / .0015) * np.exp(r.r.normal(-1, .7))
    return grains(r, d, rate, one)
def knock(r, f, d=.16, damp=55): u = T(d); return bell(f, d, [(1, 1), (1.62, .7), (2.45, .5), (3.3, .3)], damp) + .7 * bp(r.n(d), 500, 2600) * np.exp(-u * 190)
def chirp(a, b, l, tr=0): p = T(l) / l; f = a + (b - a) * p + tr * np.sin(P2 * 28 * T(l)); return (sw(f) + .12 * sw(2 * f)) * np.sin(np.pi * p ** .8) ** 1.2
def snort(r, d, f0, k=1.):                                        # rough breath through a loose throat
    u = T(d); g = np.maximum(0, np.sin(np.cumsum(P2 * f0 * (1 + .18 * lp(r.n(d), 12) / .02 * .3)) / SR)) ** 6; x = r.n(d) * g + .4 * g; return (bp(x, 180, 520) + .7 * bp(x, 900, 1700)) * np.sin(np.pi * (u / d) ** k) ** .8
def seq(d, *ev):                                                  # (time, sound, gain) placed on one line
    out = np.zeros(int(d * SR))
    for t, x, g in ev: i = int(t * SR); x = x[:max(0, len(out) - i)]; out[i:i + len(x)] += x * g
    return out
def drum(f0, f1, d, damp, r, noise=.15, tone=700): u = T(d); return sw(f1 + (f0 - f1) * np.exp(-u * 28)) * np.exp(-u * damp) + noise * lp(r.n(d), tone) * np.exp(-u * 45)
def air(r, d, lo, hi, shape=.5, up=True):                         # whoosh: noise whose brightness moves
    p = T(d) / d; e = np.sin(np.pi * p ** (np.log(.5) / np.log(shape))) ** 2; n = r.n(d); a, b, c = lp(n, lo * 1.6), bp(n, lo, hi), bp(n, hi * .6, hi * 1.5); q = p if up else 1 - p
    return (a * (1 - q) + b * 1.1 * np.sin(np.pi * q) + c * .45 * q) * e
CH = [(1, 1), (2.76, .35), (5.4, .12)]; TB = [(.5, .5), (1, 1), (1.19, .6), (1.5, .35), (2, .7), (2.74, .35), (3.76, .18), (5.2, .08)]
def _tone(m, d=.9, damp=5, parts=CH): return bell(hz(m), d, parts, damp)
def _arp(ns, gap, d=1.0): return seq(gap * len(ns) + d, *[(i * gap, _tone(n, d), .8) for i, n in enumerate(ns)])
def _slide(a, b, d): p = T(d) / d; f = a * (b / a) ** p; return (sw(f) + .2 * sw(2 * f)) * np.sin(np.pi * p) ** .6
def _horn(fs, d, vib=5): u = T(d); return lp(sum(np.sin(k * np.cumsum(P2 * f * (1 + .004 * np.sin(P2 * vib * u)) / SR)) / k ** 1.3 for f in fs for k in range(1, 9)), 2600) * np.minimum(1, u / .06) * np.minimum(1, (d - u) / .12)
def _drop(a, b, d=.16): p = T(d) / d; return sw(a + (b - a) * p ** 2) * np.sin(np.pi * p ** .5) ** 1.3
# name: (group, attack ms, reverb amount, maker). r is the seeded noise source.
FX = {
 'whoosh_soft': ('transition', 40, .15, lambda r: air(r, .8, 300, 1800)), 'whoosh_fast': ('transition', 20, .12, lambda r: air(r, .42, 500, 3000, .45)),
 'whoosh_long': ('transition', 60, .22, lambda r: air(r, 1.6, 200, 1500, .6)), 'swipe': ('transition', 15, .08, lambda r: air(r, .28, 900, 4200, .4)),
 'page_turn': ('transition', 15, .06, lambda r: air(r, .34, 1400, 5200, .3) + .5 * seq(.34, (.16, air(r, .16, 2000, 6000, .4), 1))),
 'swell_reverse': ('transition', 60, .25, lambda r: (_tone(69, 1.5, 2.2) + _tone(76, 1.5, 2.2) + .25 * bp(r.n(1.5), 600, 3000) * np.exp(-T(1.5) * 3))[::-1]),
 'riser': ('reveal', 80, .2, lambda r: (lambda p: sw(110 + 420 * p ** 2) * p * .4 + bp(r.n(1.2), 500, 3200) * p ** 2 * .6)(T(1.2) / 1.2)),
 'ping': ('reveal', 5, .25, lambda r: _tone(76)), 'ping_high': ('reveal', 5, .25, lambda r: _tone(84)), 'ping_low': ('reveal', 6, .25, lambda r: _tone(64)),
 'chime_up': ('reveal', 5, .3, lambda r: _arp((72, 76, 79, 84), .09)), 'success': ('reveal', 6, .3, lambda r: _arp((79, 83, 86), .1)),
 'sparkle': ('reveal', 5, .35, lambda r: _arp((84, 91, 88, 96, 93, 100), .06, .8)), 'shimmer': ('reveal', 60, .4, lambda r: sum(_tone(n, 2., 1.6, [(1, 1), (2.01, .3)]) * (1 + .5 * np.sin(P2 * (3 + i) * T(2.))) for i, n in enumerate((79, 84, 88, 91))) * np.minimum(1, T(2.) / .5)),
 'gong_soft': ('reveal', 12, .3, lambda r: bell(98, 3., [(1, 1), (1.48, .6), (2.09, .5), (2.56, .35), (3.4, .2)], 1.3)), 'big_reveal': ('reveal', 10, .35, lambda r: seq(2.2, (0, drum(130, 42, 1.4, 3.2, r), 1), (.02, sum(_tone(n, 2., 2) for n in (60, 67, 72, 76)), .22))),
 'thud_soft': ('impact', 6, .1, lambda r: drum(110, 62, .5, 11, r)), 'thud_deep': ('impact', 8, .14, lambda r: drum(95, 40, .9, 6, r, .12, 500)), 'boom': ('impact', 10, .3, lambda r: drum(120, 34, 1.8, 2.6, r, .5, 300)),
 'stamp': ('impact', 5, .08, lambda r: drum(170, 80, .32, 17, r, .5, 1500)), 'bounce': ('impact', 5, .08, lambda r: seq(1.1, *[(sum(.3 * .62 ** j for j in range(i)), drum(190, 95, .25, 18, r), .72 ** i) for i in range(5)])),
 'wood_knock': ('impact', 2, .025, lambda r: seq(.62, *[(t, knock(r, 330), g) for t, g in ((0, 1), (.19, .8), (.36, .9))])), 'glass_clink': ('impact', 4, .2, lambda r: bell(2100, .9, [(1, 1), (1.7, .5), (2.4, .25)], 8)),
 'tick': ('interface', 3, .04, lambda r: _tone(86, .09, 60, [(1, 1)])), 'tock': ('interface', 3, .04, lambda r: _tone(77, .1, 52, [(1, 1)])), 'pop': ('interface', 4, .05, lambda r: _drop(330, 900, .1)), 'click_soft': ('interface', 3, .03, lambda r: bp(r.n(.06), 900, 3600) * np.exp(-T(.06) * 120)),
 'key': ('interface', 3, .03, lambda r: seq(.14, (0, bp(r.n(.05), 700, 2800) * np.exp(-T(.05) * 130), 1), (.06, bp(r.n(.05), 1100, 3600) * np.exp(-T(.05) * 150), .5))), 'toggle': ('interface', 4, .06, lambda r: seq(.3, (0, _tone(72, .14, 28), 1), (.09, _tone(79, .2, 24), 1))),
 'notify': ('interface', 5, .2, lambda r: seq(1., (0, _tone(81, .7, 7), 1), (.14, _tone(88, .8, 6), .9))), 'error_soft': ('interface', 10, .1, lambda r: seq(.55, (0, lp(_horn((196,), .2), 1200), 1), (.24, lp(_horn((156,), .28), 1200), 1))),
 'boing': ('comic', 6, .08, lambda r: (lambda u: sw(180 + 160 * np.exp(-u * 5) * (1 + np.sin(P2 * 13 * u))) * np.exp(-u * 5))(T(.7))), 'slide_up': ('comic', 20, .1, lambda r: _slide(300, 1150, .6)), 'slide_down': ('comic', 20, .1, lambda r: _slide(1150, 260, .8)),
 'wobble': ('comic', 15, .1, lambda r: (lambda u: sw(260 + 60 * np.sin(P2 * 7 * u)) * np.exp(-u * 3))(T(.9))), 'uh_oh': ('comic', 12, .1, lambda r: seq(.75, (0, _slide(330, 300, .2), 1), (.3, _slide(250, 215, .36), 1))),
 'sad_brass': ('comic', 25, .15, lambda r: seq(2.1, *[(i * .36, lp(_horn((f,), .34 if i < 3 else .9, 6), 1500), 1) for i, f in enumerate((233, 220, 208, 196))])), 'drum_sting': ('comic', 5, .12, lambda r: seq(1.4, (0, drum(200, 110, .2, 18, r, .4, 2000), .8), (.14, drum(160, 85, .25, 15, r, .4, 2000), .9), (.36, bell(3300, 1., [(1, .3), (1.34, .3), (1.71, .25)], 6) + .3 * bp(r.n(1.), 3000, 7500) * np.exp(-T(1.) * 6), .5))),
 'heartbeat': ('human', 8, .02, lambda r: seq(1.7, *[(i * .8 + o, drum(82, 50, .22, 19, r, .08, 300), g) for i in range(2) for o, g in ((0, 1), (.27, .7))])), 'footstep': ('human', 3, .02, lambda r: seq(1.2, *[(i * .55 + o, x, g) for i in range(2) for o, x, g in ((0, drum(150, 85, .1, 45, r, .2, 900), .7), (.004, spray(r, .1, 900, 500, 4200) * np.exp(-T(.1) * 38), .5), (.11, spray(r, .13, 1100, 700, 5000) * np.sin(np.pi * T(.13) / .13), .35))])),
 'clap': ('human', 2, .05, lambda r: seq(1.0, *[(i * .27 + o, bp(r.n(.09), 700, 4200) * np.exp(-T(.09) * 75) + .6 * bp(r.n(.09), 1100, 1700) * np.exp(-T(.09) * 50), g) for i in range(3) for o, g in ((0, .5), (.007, .7), (.013, 1))])), 'snore': ('human', 80, .03, lambda r: seq(2.5, (0, snort(r, 1.2, 46, 1.3), 1), (1.45, bp(r.n(1.), 500, 2200) * np.sin(np.pi * T(1.)) ** 2, .10))),
 'gulp': ('human', 8, .05, lambda r: seq(.4, (0, _drop(420, 170, .14), 1), (.15, _drop(160, 420, .16), .9))), 'breath': ('human', 150, .08, lambda r: seq(2., (0, bp(r.n(.9), 700, 2600) * np.sin(np.pi * T(.9) / .9) ** 2, .7), (1., bp(r.n(1.), 400, 1700) * np.sin(np.pi * T(1.)) ** 2, 1))),
 'drop': ('nature', 4, .3, lambda r: _drop(520, 1350, .13)), 'bubbles': ('nature', 6, .06, lambda r: blips(r, 1.5, 26, 250, 1100)), 'splash': ('nature', 5, .06, lambda r: seq(1.5, (0, bp(r.n(.5), 300, 5200) * np.exp(-T(.5) * 13), .8), (.03, spray(r, 1.3, 1700, 900, 8000) * np.exp(-T(1.3) * 4), .5), (.08, blips(r, 1.3, 70, 350, 2200) * np.exp(-T(1.3) * 2.4), 1.2))),
 'bird': ('nature', 8, .06, lambda r: seq(1.7, (0, chirp(3000, 4300, .11), .7), (.17, chirp(4400, 3100, .13), .9), (.36, chirp(3500, 4700, .09), .8), (.62, chirp(4100, 3900, .42, 650), 1), (1.18, chirp(3100, 4500, .11), .7), (1.36, chirp(4600, 3000, .15), .8))), 'thunder': ('nature', 60, .3, lambda r: lp(r.n(3.), 170) * np.exp(-T(3.) * 1.3) * (1 + .7 * lp(r.n(3.), 5) / .012 * .25)),
 'rustle': ('nature', 40, .02, lambda r: spray(r, 1.1, 2600, 1300, 8000, .002) * (.25 + np.abs(lp(r.n(1.1), 9)) / .03) * np.sin(np.pi * T(1.1) / 1.1)), 'ice_crack': ('nature', 4, .25, lambda r: grains(r, .7, 16, lambda: bell(r.r.uniform(900, 2400), .12, [(1, 1), (2.3, .4)], 55) * r.r.uniform(.3, 1)) * np.exp(-T(.7) * 3)), 'gust': ('nature', 200, .1, lambda r: air(r, 2., 180, 900, .5)),
 'servo': ('machine', 20, .06, lambda r: lp(sw(210 + 160 * np.sin(np.pi * T(.6) / .6)) + .4 * sw(630 + 480 * np.sin(np.pi * T(.6) / .6)), 2400) * np.sin(np.pi * T(.6) / .6) ** .5), 'laser_soft': ('machine', 6, .2, lambda r: _slide(1500, 240, .35) * np.exp(-T(.35) * 4)), 'power_up': ('machine', 40, .15, lambda r: lp(sum(sw((90 + 330 * (T(1.1) / 1.1) ** 2) * k) / k for k in (1, 2, 3)), 1900) * np.sin(np.pi * (T(1.1) / 1.1) ** 1.6) ** .7),
 'power_down': ('machine', 30, .15, lambda r: lp(sum(sw((420 - 350 * (T(1.1) / 1.1) ** .6) * k) / k for k in (1, 2, 3)), 1700) * (1 - T(1.1) / 1.1)), 'radio_beep': ('machine', 8, .25, lambda r: bp(sw(np.full(int(.3 * SR), 1250.)), 600, 2400) * np.minimum(1, np.minimum(T(.3), .3 - T(.3)) / .02)), 'shutter': ('machine', 4, .06, lambda r: seq(.24, (0, bp(r.n(.05), 900, 4200) * np.exp(-T(.05) * 90), 1), (.09, bp(r.n(.08), 700, 3300) * np.exp(-T(.08) * 60), .8))),
 'drive_by': ('machine', 250, .1, lambda r: (lambda u: lp(sum(sw((96 - 14 * np.tanh((u - 1.2) * 4)) * k) / k for k in range(1, 7)) + .8 * lp(r.n(2.4), 700), 900) * np.exp(-((u - 1.2) / .5) ** 2))(T(2.4))), 'rocket': ('machine', 200, .2, lambda r: lp(r.n(2.6), 420) * np.sin(np.pi * (T(2.6) / 2.6) ** .7) ** .8),
 'temple_bell': ('india', 6, .35, lambda r: bell(523, 3.6, TB, 1.2)), 'school_bell': ('india', 3, .06, lambda r: seq(1.7, *[(i * .055, bell(2150 * (1 + .001 * (i % 2)), .5, [(1, 1), (1.53, .7), (2.31, .5), (3.2, .3)], 7), .55) for i in range(24)])), 'manjira': ('india', 4, .25, lambda r: bell(2650, 1.4, [(1, 1), (1.012, .8), (2.31, .3)], 4)),
 'ghungroo': ('india', 6, .12, lambda r: grains(r, .8, 45, lambda: bell(r.r.uniform(2600, 4600), .14, [(1, 1), (1.5, .4)], 32) * r.r.uniform(.2, 1)) * np.exp(-T(.8) * 3)), 'tabla_na': ('india', 3, .1, lambda r: bell(395, .6, [(1, .7), (2, 1), (3, .5), (4, .2)], 11)), 'tabla_ge': ('india', 5, .1, lambda r: (lambda u: sw(88 + 34 * (1 - np.exp(-u * 9))) * np.exp(-u * 6))(T(.7))), 'dholak': ('india', 4, .1, lambda r: seq(.9, (0, drum(130, 82, .4, 10, r), 1), (.24, bell(330, .25, [(1, 1), (2.1, .5)], 22), .7), (.42, bell(330, .25, [(1, 1), (2.1, .5)], 22), .6), (.56, drum(140, 90, .34, 11, r), .9))),
 'tanpura': ('india', 25, .3, lambda r: seq(3.2, *[(i * .42, pluck(hz(n), 2.4, r, .35, .9985), g) for i, (n, g) in enumerate(((55, .7), (60, 1), (60, 1), (48, 1)))])), 'sitar': ('india', 5, .25, lambda r: seq(1.8, (0, pluck(hz(60), 1.2, r, .9, .996), .8), (.2, pluck(hz(64), 1.2, r, .9, .996), .8), (.4, pluck(hz(67), 1.4, r, .9, .997), 1))),
 'shankh': ('india', 180, .35, lambda r: (lambda u: lp(sum(np.sin(k * np.cumsum(P2 * 233 * (1 - .12 * np.exp(-u * 6)) * (1 + .003 * np.sin(P2 * 5 * u)) / SR)) / k ** 1.5 for k in range(1, 8)) + .05 * bp(r.n(2.6), 300, 1500), 1700) * np.minimum(1, u / .35) * np.minimum(1, (2.6 - u) / .7))(T(2.6))), 'cooker_whistle': ('india', 180, .15, lambda r: (bp(r.n(1.8), 1900, 4200) * .5 + .5 * sw(2350 + 60 * np.sin(P2 * 9 * T(1.8)))) * np.sin(np.pi * (T(1.8) / 1.8) ** .6) ** .8), 'chai_pour': ('india', 150, .02, lambda r: (blips(r, 2.4, 150, 450, 2600) + .16 * spray(r, 2.4, 4000, 800, 6000)) * np.sin(np.pi * T(2.4) / 2.4) ** .4), 'auto_horn': ('india', 15, .1, lambda r: seq(.62, (0, _horn((392, 494), .2), 1), (.28, _horn((392, 494), .3), 1)))}
_ir = {}
def room(x, g, d=1.6):                                            # soft stereo reverb
    if d not in _ir: n = int(d * SR); q = lp(np.random.default_rng(5).normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 4 / d * 1.4)[:, None], 4200); q[:int(.012 * SR)] = 0; _ir[d] = q / np.sqrt((q ** 2).sum(0))
    x = np.stack([x, x], 1) if x.ndim == 1 else x; x = np.pad(x, ((0, int(d * SR * .6)), (0, 0))); return x + g * np.stack([fftconvolve(x[:, c], _ir[d][:, c])[:len(x)] for c in (0, 1)], 1)
def smooth(x, attack=6, db=PEAK_DB):
    """No DC, no harsh top end, audible on phones, curved fade-in, natural tail with curved fade-out, exact peak."""
    x = lp(hp(x, 28), 10500); m = np.abs(x).max(); low = 1 - (hp(x, 220) ** 2).sum() / (x ** 2).sum()
    if low > .6: h = bp(np.tanh(x / m * 3.2), 230, 1100); x = x + h * m * .6 * min(1, (low - .6) / .15) / np.abs(h).max()      # phone speakers cannot play deep bass: add harmonics
    e = np.abs(x).max(1); keep = np.nonzero(e > e.max() * 10 ** (-52 / 20))[0]; x = x[max(0, keep[0] - 48):keep[-1] + 1].copy()
    a = max(int(attack / 1000 * SR), 96); b = min(max(int(.045 * SR), len(x) // 4), len(x) - a); c = lambda n: .5 - .5 * np.cos(np.pi * np.arange(n) / n)
    x[:a] *= c(a)[:, None]; x[-b:] *= c(b)[::-1][:, None]; x[-1] = 0; return x * 10 ** (db / 20) / peak(x)
@lru_cache(None)
def fx(name, semitones=0.):
    if name not in FX: raise KeyError(f'no effect "{name}". Choose from: {", ".join(FX)}')
    _, at, rv, make = FX[name]; x = make(R(name))
    if semitones: k = 2 ** (semitones / 12); i = np.arange(0, len(x) - 1, k); x = np.interp(i, np.arange(len(x)), x)
    return smooth(room(x, rv), at)
# ---------- ambience: 12 s, stereo, loops without a seam
def _lfo(f, d, n, ph=0): f = round(f * 12) / 12; return 1 - d + d * np.sin(P2 * f * np.arange(n) / SR + ph)
BEDS = dict(sea=lambda r, n: bp(r.n(n), 110, 1300) * _lfo(.17, .5, int(n * SR)), wind=lambda r, n: bp(r.n(n), 160, 620) * _lfo(.25, .4, int(n * SR)), rain=lambda r, n: spray(r, n, 5200, 900, 9000, .0015) + .45 * spray(r, n, 90, 500, 3500, .006) + .10 * bp(r.n(n), 700, 6000),
 night=lambda r, n: sw(np.full(int(n * SR), 3150.)) * np.clip(_lfo(17, .5, int(n * SR)) * 2 - 1, 0, 1) * np.clip(_lfo(.75, .5, int(n * SR)) * 1.6 - .6, 0, 1) * .5 + .5 * lp(r.n(n), 400), forest=lambda r, n: bp(r.n(n), 500, 2400) * .035 * _lfo(.17, .3, int(n * SR)) + seq(n, *[(t, FX['bird'][3](R(f'b{i}')), .25 + .25 * (i % 3)) for i, t in enumerate((.6, 2.9, 4.1, 6.8, 8.6, 10.0))]), room=lambda r, n: lp(r.n(n), 260), space=lambda r, n: lp(r.n(n), 120) * 1.4 + .25 * sw(np.full(int(n * SR), 55.)) * _lfo(.17, .3, int(n * SR)), underwater=lambda r, n: lp(r.n(n), 330) * _lfo(.33, .3, int(n * SR)) + .3 * grains(r, n, 3, lambda: _drop(220, 480, .13) * r.r.uniform(.3, 1)), stream=lambda r, n: blips(r, n, 170, 380, 2400) + .10 * spray(r, n, 5000, 700, 6000),
 city=lambda r, n: lp(r.n(n), 420) + .25 * bp(r.n(n), 500, 1500) * _lfo(.17, .5, int(n * SR)), engine=lambda r, n: lp(sum(np.sin(P2 * 58 * k * np.arange(int(n * SR)) / SR) / k for k in range(1, 6)), 420) * _lfo(9, .12, int(n * SR)) + .5 * lp(r.n(n), 300), fire=lambda r, n: spray(r, n, 16, 700, 7000, .0025, 1.0) * 1.0 + .25 * spray(r, n, 160, 1200, 8000, .001, .8) + .05 * lp(r.n(n), 260),
 cave=lambda r, n: lp(r.n(n), 180) + seq(n, *[(t, room(_drop(620, 1500, .12), .9)[:, 0], .7) for t in (1.3, 4.9, 7.2, 10.1)]), static_soft=lambda r, n: bp(r.n(n), 1200, 5200) * _lfo(.5, .15, int(n * SR)))
@lru_cache(None)
def loop(name, d=12., rms_db=-30.):
    if name not in BEDS: raise KeyError(f'no ambience "{name}". Choose from: {", ".join(BEDS)}')
    k = int(1.5 * SR); n = int(d * SR); ch = [BEDS[name](R(name + s), d + 1.5)[:n + k] for s in ('L', 'R')]; m = (ch[0] + ch[1]) * .5; x = np.stack([m * .6 + ch[0] * .5, m * .6 + ch[1] * .5], 1)
    x = lp(hp(x, 28), 9500); u = np.arange(k)[:, None] / k; a, b = (u, 1 - u) if name == 'engine' else (np.sin(u * np.pi / 2), np.cos(u * np.pi / 2)); x[:k] = x[:k] * a + x[n:n + k] * b; x = x[:n]        # the end is folded into the start
    return x * 10 ** (rms_db / 20) / np.sqrt((x ** 2).mean())
# ---------- music: tempo, 4 chords (bass, notes), drum level, lead style
MOODS = dict(curious=(104, [(50, [57, 62, 65, 69]), (46, [58, 62, 65, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67])], 1., 'pluck'), wonder=(100, [(41, [57, 60, 64, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67]), (45, [57, 60, 64, 67])], .8, 'pluck'),
 playful=(112, [(43, [55, 59, 62, 66]), (40, [55, 59, 64, 66]), (48, [55, 60, 64, 67]), (50, [57, 62, 66, 69])], 1.1, 'marimba'), tense=(116, [(45, [57, 60, 64, 69]), (43, [55, 59, 62, 67]), (41, [57, 60, 65, 69]), (40, [56, 59, 64, 68])], 1.1, 'pluck'),
 night=(92, [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (38, [57, 62, 65, 69]), (40, [55, 59, 64, 67])], .6, 'bell'), calm=(76, [(48, [55, 60, 64, 67]), (45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (43, [55, 59, 62, 67])], 0., 'bell'),
 epic=(90, [(38, [57, 62, 65, 69]), (46, [58, 62, 65, 70]), (43, [58, 62, 67, 70]), (45, [57, 61, 64, 69])], 1.3, 'strings'), mystery=(84, [(40, [55, 59, 64, 66]), (36, [55, 60, 64, 67]), (45, [57, 60, 64, 71]), (47, [54, 59, 63, 66])], .4, 'bell'),
 devotional=(72, [(48, [55, 60, 64, 67]), (48, [55, 60, 62, 67]), (45, [57, 60, 64, 67]), (48, [55, 60, 64, 67])], .7, 'flute'), folk=(108, [(50, [57, 62, 66, 69]), (43, [55, 59, 62, 67]), (45, [57, 61, 64, 69]), (50, [57, 62, 66, 69])], 1.2, 'sitar'))
@lru_cache(None)
def song(mood):
    """Eight bars. Notes that ring past the end wrap round to the start, so the loop has no gap."""
    bpm, ch, dr, lead = MOODS[mood]; bt = 60 / bpm; bar = 4 * bt; N = int(round(8 * bar * SR)); M, D = np.zeros((N, 2)), np.zeros((N, 2)); r = R(mood); ind = mood in ('devotional', 'folk')
    def put(B, x, t, g, pan=0.): i = (int(t * SR) + np.arange(len(x))) % N; np.add.at(B[:, 0], i, x * g * np.cos((pan + 1) * np.pi / 4)); np.add.at(B[:, 1], i, x * g * np.sin((pan + 1) * np.pi / 4))
    def voice(m, d):
        u = T(d); f = hz(m); a = np.minimum(1, u / .008)
        if lead == 'marimba': return bell(f, d, [(1, 1), (3.9, .22)], 9) * a
        if lead == 'bell': return bell(f, d, [(1, 1), (2, .25), (3.01, .1)], 3.4) * a
        if lead == 'sitar': return pluck(f, d, r, .7, .995) * .8 * a
        if lead == 'flute': v = np.cumsum(P2 * f * (1 + .006 * np.sin(P2 * 5 * u) * np.minimum(1, u / .4)) / SR); return (np.sin(v) + .22 * np.sin(2 * v) + .05 * np.sin(3 * v) + .03 * bp(r.n(d)[:len(u)], 800, 3000)) * np.minimum(1, u / .09) * np.minimum(1, (d - u) / .16)
        return (np.sin(P2 * f * u) + .3 * np.sin(2 * P2 * f * u)) * np.exp(-u * 7) * a
    for b in range(8):
        t0 = b * bar; root, notes = ch[b % 4]; d = bar + 1.2; u = T(d); env = np.sin(np.pi / 2 * np.minimum(1, u / .8)) ** 2 * np.sin(np.pi / 2 * np.minimum(1, (d - u) / 1.2)) ** 2
        for i, m in enumerate(notes):
            for det, pn in ((-.06, -.7), (.05, .7)): ph = P2 * hz(m + det) * u; put(M, sum(np.sin(ph * k + k * i) / k ** (1.35 if lead == 'strings' else 1.7) for k in range(1, 6)) * env, t0, .05, pn)
        u = T(bar); put(M, (np.sin(P2 * hz(root - 12) * u) + .35 * np.sin(P2 * hz(root) * u)) * np.minimum(1, u / .02) * np.exp(-u * .5) * np.sin(np.pi / 2 * np.minimum(1, (bar - u) / .12)), t0, .15)
        if mood == 'devotional':
            for i, n in enumerate((55, 60, 60, 48)): put(M, pluck(hz(n), 3., r, .3, .9985) * np.minimum(1, T(3.) / .02), t0 + i * bt, .10, (-.4, .3, -.1, .4)[i])
        if lead == 'flute': mel = [(0, 72, 1.4), (1.5, 74, .5), (2, 76, 1.9)], [(0, 79, 1.4), (1.5, 76, .5), (2, 74, 1.9)], [(0, 76, 1), (1, 74, 1), (2, 72, 1.9)], [(0, 67, 1.4), (1.5, 69, .5), (2, 72, 1.9)]; [put(M, voice(m, l * bt + .15), t0 + q * bt, .07, .15) for q, m, l in mel[b % 4] if b < 4 or q != 1.5]
        else:
            for k, j in enumerate((0, 2, 3, 5, 1, 6, 3, 4) if b % 2 == 0 else (3, 5, 2, 4, 6, 5, 3, 1)):
                if lead in ('bell', 'strings') and k % 2: continue
                x = voice((notes + [q + 12 for q in notes])[j] + 12, .9 if lead != 'bell' else 1.6)
                for e in range(3): put(M, x, t0 + k * bt / 2 + e * bt * .75, .055 * .42 ** e, (-.5, .5, -.3)[e])
        for k in range(8):
            q = t0 + k * bt / 2
            if not dr: break
            if ind:
                s = ('ge', '', 'na', 'na', 'ge', '', 'na', '')[k] if mood == 'devotional' else ('ge', 'na', 'na', 'ge', 'na', 'ge', 'na', 'na')[k]
                if s: x = fx('tabla_' + s)[:, 0]; put(D, x * 2.5, q, (.20 if s == 'ge' else .07) * dr, -.15 if s == 'ge' else .15)
            else:
                if k % 4 == 0: u = T(.32); put(D, sw(48 + 80 * np.exp(-u * 30)) * np.exp(-u * 12) * np.minimum(1, u / .004), q, .40 * dr)
                if k % 4 == 2: put(D, bp(r.n(.26), 1200, 6000) * np.exp(-T(.26) * 26) * np.minimum(1, T(.26) / .004), q, .05 * dr)
                put(D, bp(r.n(.07), 5000, 9500) * np.exp(-T(.07) * 70) * np.minimum(1, T(.07) / .004), q, .022 * dr, .3)
    q = lambda x, g: x + g * (np.stack([fftconvolve(np.concatenate([x[-SR * 2:, c], x[:, c]]), room_ir()[:, c])[SR * 2:SR * 2 + N] for c in (0, 1)], 1)); w = lambda x, f: lp(np.concatenate([x[-SR:], x]), f)[SR:]
    M = q(w(M, 5200), .45); D = w(D, 9500); k = 10 ** (-25 / 20) / np.sqrt(((M + D) ** 2).mean()); return M * k, D * k
def room_ir(): room(np.zeros(100), 0, 1.6); return _ir[1.6]
if __name__ == '__main__':
    import soundfile as sf
    out = sys.argv[1]; cat = []
    for kind, names in (('effects', FX), ('ambience', BEDS), ('music', MOODS)):
        for n in names:
            g = FX[n][0] if kind == 'effects' else ''; p = os.path.join(kind, g); os.makedirs(os.path.join(out, p), exist_ok=True)
            x = fx(n) if kind == 'effects' else loop(n) if kind == 'ambience' else sum(song(n)); f = os.path.join(p, n + ('.wav' if kind == 'effects' else '.flac')); sf.write(os.path.join(out, f), x, SR, subtype='PCM_16')
            cat.append(dict(name=n, kind=kind, group=g or None, file=f.replace(os.sep, '/'), seconds=round(len(x) / SR, 2), peak_dbfs=round(20 * np.log10(peak(x)), 2), loops=kind != 'effects', licence='original, generated by soundlib.py'))
    json.dump(cat, open(os.path.join(out, 'catalog.json'), 'w'), indent=1); print(len(cat), 'sounds')
