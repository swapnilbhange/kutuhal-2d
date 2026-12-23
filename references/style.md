# Visual style

**In a sentence:** flat shapes, one thick dark outline, warm characters on deep blue backgrounds, one gold accent, very large condensed titles.

### 5.1 Tokens

| Token | Value | Use |
|---|---|---|
| Outline | `(.055, .08, .15)` navy, never black | every shape |
| Outline width | 6–8 px on props, 1.7 rig units on characters | constant across the video |
| Gold | `(1, .83, .5)` | the key number or word |
| Green / Red | `(.5,.95,.62)` / `(1,.46,.38)` | right, safe / wrong, danger |
| Light blue | `(.62,.84,1)` | second item in a comparison |
| Background | deep navy to blue gradient with faint noise | diagrams and numbers |
| Shading | one darker tone on the right and bottom | everything, light from top left |
| Title font | Big Shoulders Display Black, 110–216 px | headings and numbers |
| Body font | DM Sans Bold, 36–62 px | captions and labels |
| Devanagari | Noto Sans Devanagari Bold and Black | Hindi and Marathi |

Rules: at most three strong colours in a scene. Text always gets a soft dark halo. The smallest readable text is 34 px, and 40 px or more is better. Never put text on a busy area without a panel.

### 5.2 Layout on 1080 × 1920

| Zone | y | Content |
|---|---|---|
| Top interface | 0–270 | nothing important |
| Heading | 270–440 | two to four words, plus one small line |
| Stage | 480–1300 | the action; characters stand at y ≈ 1300 |
| Captions | 1440 baseline | two to five words |
| Bottom interface | 1580–1920 | background only |
| Right edge, lower half | last 120 px | no text (like and share buttons) |

**Lesson from research.** Instagram publishes no pixel margins for ordinary Reels. Its ad guidance works out to about [270 px at the top, 672 px at the bottom and 65 px at each side](https://www.lilachbullock.com/instagram-reels-safe-zone/). The 13 delivered Reels had captions near y = 1545, which clears most organic estimates (250–340 px) but not the ad margin. The new default is 1440. For a Reel that will be **boosted as an ad**, use `captions(..., y=1200)` with `shade(c, cap=1200)` and stand the characters at about y = 1080.
