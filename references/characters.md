# Characters

One rig draws everyone. A character is only a set of fields, so a new person takes one line.

### 8.1 The cast

| Name | Who | Good for |
|---|---|---|
| **Aarav** | young man, yellow tee | default guide, "you" |
| **Meera** | young woman, ponytail | default guide, student, friend |
| **Kabir** | boy, spiky hair, shorts | curiosity, school, simple questions |
| **Tara** | girl, pigtails, frock | wonder, family scenes |
| **Ajoba** | grandfather, kurta, cane, moustache | history, ageing, wisdom, gentle humour |
| **Aaji** | grandmother, green saree, bun | home remedies, tradition, stories |
| **Nandini** | woman, purple saree, braid | festivals, family, culture |
| **DrIyer** | scientist, lab coat, glasses, flask | experiments, health, evidence |
| **Rohan** | man in a suit and tie | money, office, business |
| **Ganpat** | farmer, turban, kurta, moustache | farming, weather, villages |
| **Kavita** | engineer, hard hat, safety vest | building, machines, engineering |
| **ChefSam** | chef, tall hat, beard, ladle | food and kitchen science |
| **Astro** | astronaut with a clear helmet | space |
| **Bolt** | small robot with a screen face | AI, computers, data |

**Poses (16):** stand, wave, point, present, shrug, think, cheer, hug, cheeks, hips, walk, run, sit, fall, hold, talk. `talk=` opens the mouth in any pose, and `held=` puts a drawn object in the right hand.

**Moods (15):** smile, laugh, neutral, surprised, worried, sad, cry, angry, grit, tired, sleep, yawn, puff, think, wink.

### 8.2 Choosing from the script

1. **Who does it happen to?** "You" is Aarav or Meera. Alternate between videos.
2. **Who would know this?** Bring in an expert for one or two sentences only.
3. **Is there a contrast?** Child and grandparent, farmer and banker, human and robot.
4. **Use one lead and at most two others.** The lead appears in the hook and at the end.
5. `suggest(script)` gives a first list from keywords. Treat it as a hint and overrule it freely.
6. Avoid stereotypes: women as engineers and scientists, men cooking, elders using phones. Vary skin tones across the series.

### 8.3 Customising

```python
draw(c, 'meera', x, y, 520, t, 'smile', 'wave')                                # as is
draw(c, {'base': 'meera', 'top': 'labcoat', 'glasses': True}, ...)             # Meera the scientist
draw(c, {'base': 'kabir', 'top': 'hoodie', 'top_col': [.4, .3, .7], 'hat': 'cap'}, ...)
draw(c, 'bolt', x, y, 420, t, 'surprised', 'talk', talk=.7, flip=True)         # facing left, speaking
draw(c, 'astro', x, y, 520, t, tint=((.6, .75, 1), .5))                        # cold blue light
draw(c, 'ajoba', x, y, 520, t, pose='hold', held=my_cup)                       # any prop you draw
```

| Field | Values |
|---|---|
| `skin` | fair, wheat, tan, brown, deep |
| `hair` | short, side, curly, spiky, bald, bun, long, ponytail, pigtails, braid, bob |
| `hat` | turban, cap, chef, hardhat, topi, crown |
| `top` | tee, shirt, hoodie, kurta, labcoat, saree, dress, suit, vest, space |
| `legs` | jeans, shorts, skirt, dhoti |
| `prop` | cane, book, phone, mic, magnifier, pointer, flask, ladle |
| `face_hair` | moustache, beard |
| `height`, `head`, `girth`, `stoop` | child about .65 / 1.3 / 1 / 0; elder about .9 / 1 / 1 / .45 |
| `top_col`, `accent`, `legs_col`, `hair_col`, `shoes` | RGB from 0 to 1 |
| `glasses`, `bindi`, `earrings` | true or false |

An unknown field raises an error, so typing mistakes are caught early. Save a project's people in `cast.json`:

```json
{ "lead": { "base": "aarav", "top": "hoodie", "top_col": [0.36, 0.62, 0.9] },
  "expert": { "base": "driyer", "prop": "magnifier" } }
```

### 8.4 Acting rules

- **Faces lead the words.** Change the mood about 0.15 s before the surprising word.
- **Look at the thing.** Use `look` toward the number or the other person.
- **Size:** 420–560 px for a full body, 850 px or more when the emotion matters.
- **Give two characters different phases** by adding an offset to `t`, or they breathe together.
- **No gore.** Danger is shown with a face, a colour and a freeze before the impact.
- Lip movement: `talk = abs(sin(11*t)) * .8` while a segment is spoken. For better sync, use the loudness of `voice.wav` at `t`.

### 8.5 Adding a character

Add one line to `CAST` and one keyword pattern to `ROLES`. If a new garment or hairstyle is needed, add a branch in `human()` or `head()`, then redraw the full character sheet, because one change can affect everyone.
