# Scene cookbook

Pick a different pattern for each sentence. Do not repeat a pattern back to back.

| Pattern | When the sentence… | Seen in |
|---|---|---|
| **Split screen** | compares two states | blue day and red sunset |
| **Spin-up counter** | gives one big number | 1,674 km/h, 1,000,000,000 |
| **Falling ruler** | measures depth or distance | ocean dive, metres flown |
| **Grid fill** | says "a thousand of these" | 1,000 squares, 32 years |
| **Calendar or clock** | turns a number into time | 11.6 days, hours awake |
| **Cross-section** | explains the inside | fingertip, Earth and its air |
| **X-ray overlay** | shows hidden parts | nerves and vessels in a hand |
| **Two-lane race** | compares speed or skill | wet marbles |
| **Number line with a zoom lens** | shows people misjudge scale | where a million sits |
| **Wrong answer, big cross** | busts a myth | the sponge |
| **Follow camera** | has something moving fast | flying beside the person |
| **Point of view** | is about what you would see | eyelids closing at the wheel |
| **World changes around a still person** | is about conditions | seven planets |
| **Day to night time-lapse** | is about long time | the room over 72 hours |
| **Map or globe with a path** | is about places | steps to the Moon |
| **Rewind to an old object** | is about the past | a 1990s television and cassette |
| **Callback** | is the last fact | your sunset is someone's blue sky |

**Scene template**

```python
def scene_name(t):
    u = t - T[3]                              # seconds since this scene began
    a, s, c = canvas(BG)                      # 1. background
    # 2. set and props, 3. character, 4. device (counter, bars, ruler)
    draw(c, 'meera', 330, 1300, 520, t, 'surprised', 'point', look=.6)
    shade(c); heading(c, 'SHORT TITLE', 'one small helpful line', eo(u / .4))   # 5. text
    captions(c, V, t); s.flush(); return a[..., :3]                             # 6. captions last
```

**Drawing order is always:** background, far objects, props, characters, front objects, shade, heading, captions.
