# Movement

### 6.1 The motion vocabulary

| Motion | Formula | Time | Use |
|---|---|---|---|
| Arrive | `eo(u/.4)` ease-out | 0.3–0.6 s | titles, bars, panels |
| Fade or move camera | `ss(a,b,t)` smoothstep | 0.3–1.5 s | anything that must feel calm |
| Impact pop | `pop(u)` 1.2 → 1 | 0.3 s | a word that lands |
| Shake | `shake(u)` decaying sine | 0.4 s | crash, stop, stamp |
| Idle breath | `sin(2t)`, half a unit | always | no character is ever frozen |
| Blink | 3.5% of a 3.2 s cycle | always | offset per character |
| Counter | `ss` from the first word to the number word | 1–4 s | big numbers |
| Crossfade | 0.28 s before each new sentence | every cut | built into `timeline()` |
| Draw-on line | progress 0 → 1 | 0.6–1.2 s | graphs, paths, routes |
| Particles | position = function of `t` and a random seed | loop | rain, bubbles, sparks, confetti |

### 6.2 Principles

1. **Something new every 2–3 seconds**: a new object, a changed number, a changed face.
2. **Move on the word.** Start the motion about 0.1 s before the word so picture and sound feel together.
3. **One main movement at a time.** Everything else only idles.
4. **Real physics where it is the subject.** Fall heights, speeds and orbits were computed. If scale is broken, say so on screen ("not to scale").
5. **Slow motion is a tool.** One second was stretched to 12 with a stopwatch.
6. **Cause before effect.** Show the ground stop, then the person fly.
7. **Never use sequential fake-random numbers for x and y** such as `i*97` and `i*211`: they line up in visible diagonal streaks. Use a seeded random table.
