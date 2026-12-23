# Using the plugin

You talk to Claude in plain words. You do not need to run any commands yourself.

## Make a video

**From a question**

> Make a 2D reel about why we yawn.

**From your own script**

> Make a 2D reel from this script. Keep my words exactly.
>
> Why do fingers wrinkle in water? …

**With more direction**

> Make a 45-second 2D reel about monsoon clouds for school children. Use Ganpat and Tara, folk music, and a Marathi heading at the end.

If Claude does not pick the plugin on its own, start with `/kutuhal-2d:make-2d-reel`.

A script of about 150 words makes a 60-second video.

### What you receive

- `final.mp4`, the video
- `voice.srt`, subtitles you can upload
- `sheet.jpg`, small pictures from the whole video
- A table of facts with sources, and a caption to paste

## Change the characters

![The cast](images/character-sheet.png)

> Show me the cast.

> Make Meera a scientist with a lab coat and glasses.

| Character | Who |
|---|---|
| Aarav, Meera | Young man and young woman, the usual guides |
| Kabir, Tara | Boy and girl |
| Ajoba, Aaji | Grandfather and grandmother |
| Nandini | Woman in a purple saree |
| DrIyer | Scientist |
| Rohan | Man in a suit |
| Ganpat | Farmer |
| Kavita | Engineer |
| ChefSam | Chef |
| Astro | Astronaut |
| Bolt | Small robot |

You can change skin tone, hair, clothes, colours, hats, glasses and what they hold. Ask Claude to save your characters in `cast.json` to keep them the same in the next video.

## Change the sound

> The music is too loud.

> Use the mystery mood, and add thunder when she says "storm".

The picture is not drawn again, so this is quick.

**Music moods:** curious, wonder, playful, tense, night, calm, epic, mystery, devotional, folk

## Fix one scene

> In the third scene the title covers her face. Fix only that scene.

## Run the tools yourself

This is for people who want to edit the code. Run these from a copy of the repository.

```bash
bash engine/setup.sh "$PWD" ~/kutuhal-data/tts        # once: packages and voice models
export NARR_HOME=~/kutuhal-data/tts
PY=~/kutuhal-data/venv/bin/python
cp -r examples/thunder-and-lightning ~/my-video

$PY engine/narrate.py ~/my-video/job.json ~/my-video  # voice and word timings
$PY engine/render.py ~/my-video still 1.2 8.8 25      # pictures at these seconds
$PY engine/render.py ~/my-video all                   # the full video
```

| Command | What it does |
|---|---|
| `still 1 5 9` | Draws those moments into `still.jpg` |
| `sound` | Builds the sound again |
| `chunks 0 3` | Draws parts 0 and 3 again. The video is split into parts 0 to 7. |
| `join` | Puts the parts and the sound together |
| `check` | Checks `final.mp4` and draws `sheet.jpg` |
| `all` | Draws every part, builds the sound, joins and checks |

Each project folder holds three files that you or Claude write:

| File | What it holds |
|---|---|
| `job.json` | The script, voice, speed and pauses |
| `scenes.py` | One function for each sentence |
| `sound.py` | The music and the effects |

Timings follow the words. `V.at(1, 'degrees')` means "when the word *degrees* is spoken in the second sentence". If you change the script, run `narrate.py` again and check that every word used in `V.at` is still there.
