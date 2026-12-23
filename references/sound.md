# Sound

### 9.1 Voice

- Engine: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache-licensed weights, runs offline. Default `am_michael` at 1.05.
- Every line is transcribed by a second model and compared with the script. Real errors show up as `CHECK`. Number spelling and same-sound words such as "tea" and "T" are harmless.
- **Hard names:** add an `ipa` map in `job.json`, for example `"ipa": {"Ganpat": "ɡˈʌnpət"}`.

### 9.2 The sound library: original, no API

`engine/soundlib.py` creates every sound from maths: **73 effects, 14 ambience loops and 10 music moods**. Nothing is downloaded or sampled, so there is no API key, no licence to check and no credit line to add.

**What was learned from Openverse.** Openverse is a search index. Its audio comes from [Freesound, Jamendo and Wikimedia Commons](https://make.wordpress.org/openverse/2022/11/16/openverse-now-includes-over-1-million-audio-records/), and each file keeps its own licence. The useful ideas were copied, not the sounds: named categories, length and loop information, and one searchable catalogue (`catalog.json`). The groups below also follow the spirit of Freesound's [Broad Sound Taxonomy](https://blog.freesound.org/?p=2206).

| Group | Use for | Names |
|---|---|---|
| **transition** | scene changes | `whoosh_soft`, `whoosh_fast`, `whoosh_long`, `swipe`, `page_turn`, `swell_reverse` |
| **reveal** | a fact, number or answer lands | `riser`, `ping`, `ping_high`, `ping_low`, `chime_up`, `success`, `sparkle`, `shimmer`, `gong_soft`, `big_reveal` |
| **impact** | landing, stamp, stop | `thud_soft`, `thud_deep`, `boom`, `stamp`, `bounce`, `wood_knock`, `glass_clink` |
| **interface** | counters, labels, buttons | `tick`, `tock`, `pop`, `click_soft`, `key`, `toggle`, `notify`, `error_soft` |
| **comic** | jokes, wrong guesses | `boing`, `slide_up`, `slide_down`, `wobble`, `uh_oh`, `sad_brass`, `drum_sting` |
| **human** | body and people | `heartbeat`, `footstep`, `clap`, `snore`, `gulp`, `breath` |
| **nature** | weather, water, animals | `drop`, `bubbles`, `splash`, `bird`, `thunder`, `rustle`, `ice_crack`, `gust` |
| **machine** | space, robots, vehicles | `servo`, `laser_soft`, `power_up`, `power_down`, `radio_beep`, `shutter`, `drive_by`, `rocket` |
| **india** | local colour: temple, school, street, kitchen, music | `temple_bell`, `school_bell`, `manjira`, `ghungroo`, `tabla_na`, `tabla_ge`, `dholak`, `tanpura`, `sitar`, `shankh`, `cooker_whistle`, `chai_pour`, `auto_horn` |

**Ambience** (12-second loops with no seam): `sea`, `wind`, `rain`, `night`, `forest`, `room`, `space`, `underwater`, `stream`, `city`, `engine`, `fire`, `cave`, `static_soft`

**How realistic are they?** A sound-recognition model was used as a second listener. It clearly recognised the whooshes, bells, dings, wood knock, whistle, thunder, rain, stream, forest birds and night insects. Tuned effects are meant to sound like cartoon sound design. `clap`, `footstep`, `snore`, `heartbeat` and `fire` are stylised, not lifelike. No person has judged them yet: listen once and delete what you dislike.

### 9.3 Music

Eight bars per mood. Notes that ring past the end are folded into the beginning, so loops have no gap. Drums are a separate layer that can fade out alone.

| Mood | Tempo | Lead sound | Topics |
|---|---|---|---|
| curious | 104 | soft pluck | default science |
| wonder | 100 | soft pluck | sky, space, nature |
| playful | 112 | marimba | numbers, animals, everyday |
| tense | 116 | soft pluck | danger, what-if |
| night | 92 | bell | sleep, deep sea |
| calm | 76 | bell, no drums | reflection, endings |
| epic | 90 | wide pads | huge scale, history |
| mystery | 84 | bell | unsolved questions |
| devotional | 72 | flute, tanpura, tabla | faith, philosophy |
| folk | 108 | sitar-like string, tabla | villages, festivals, India |

`m.music('curious', quiet=[(a, b)])` fades the drums out for a reveal and back in. **Silence is an effect.**

### 9.4 Using effects

```python
def build(m):
    m.music('wonder', quiet=[(T[8], 99)])
    m.scene(T[1:-1])                                  # a soft whoosh just before every cut
    m.bed('sea', 0, T[2], level=.8)                   # place sound, fades by itself
    m.add('ping', V.at(1, 'million'))                 # level 1 = the full -8 dB
    m.add('thud_soft', V.at(3, 'stops'), pan=-.3)
    m.add('ping', V.at(4, 'red'), pitch=-7)           # lower note for bad news
    m.roll(T[1] + .2, V.at(1, 'days'))                # counter ticks, quieter by design
    m.repeat('heartbeat', T[5], T[6], 1.6)
```

- 2–4 effects per scene. If everything makes a noise, nothing stands out.
- Main effects use level 1. Supporting effects use .3 to .6.
- Rising sounds for good news, falling sounds for bad.
- A wrong name stops with the full list of valid names.

### 9.5 The smoothness rules

Every effect passes through `smooth()`, and the mixer adds two more steps:

1. **Curved fade-in**, from 2 ms for a knock to 250 ms for a passing car. Nothing starts with a click.
2. **Natural tail** with a curved fade-out over the last quarter. Every file ends at true silence.
3. **No harsh top end**: everything above about 10 kHz is rolled off.
4. **No rumble or offset** below 28 Hz.
5. **Audible on phones**: deep thuds get extra harmonics above 230 Hz, because phone speakers cannot play 50–80 Hz.
6. **Look-ahead limiter**: when sounds overlap, the level is eased down before the peak arrives.
7. **Gentle ducking**: music dips over about 60 ms when speech starts and returns over about 300 ms.
8. Counter ticks are never closer than 45 ms.

### 9.6 Levels

| Item | Setting |
|---|---|
| **Effects** | **peak at -8 dBFS in the finished mix**, including when they overlap |
| Voice and music | raised or lowered together to reach the loudness target; effects are not moved |
| Music | about 8 dB under the voice, dipping by up to 55% while someone speaks |
| Ambience | about -30 dB RMS |
| Whole video | -14 LUFS, true peak below -1.5 dB |
| Format | AAC 256 kb/s, 48 kHz |

**Fixed here:** in the first 13 Reels, -8 dB was set *before* the final loudness step, which could then move it. Now loudness is reached by adjusting voice and music only. Each build prints the measured effects peak and saves `mix_effects.wav`, so the level can be checked.
