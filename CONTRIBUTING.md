# Contributing

Thank you for helping. You do not need to be a programmer: testing the install and checking facts are just as useful.

## Good first contributions

1. **Try the install on a Mac or on Windows** and report what happened. These steps are untested.
2. **Listen to the sounds** and tell us which ones to drop or fix.
3. **Report a wrong fact** in an example, with a source.
4. **Add an example project.**
5. **Work on a missing feature:** Hindi or Marathi narration, lip movement that follows the voice, or 16:9 layouts.

## Report a problem

Open an issue with your system, your Python version, what you asked Claude, and the full error message. Check first that it contains nothing private.

## Change the code

Follow [Installing](docs/INSTALL.md) first, then load your own copy:

```bash
git clone https://github.com/YOUR-NAME/kutuhal-2d.git
cd kutuhal-2d
git checkout -b my-change
claude --plugin-dir .
```

After an edit, run `/reload-plugins` in Claude Code.

### Rules that keep the engine working

- **A picture depends only on the time.** `frame(t)` must give the same result every time. Do not carry anything over between frames.
- **Use a seeded random table** for rain, snow or stars, never `random()` while drawing.
- **Tie movement and sound to a spoken word** with `V.at(...)`, not to a typed time.
- **Generate sounds in code.** Do not add recordings or samples.
- **Do not add downloaded packages or voice models** to the repository. It changes which licences apply.

### Check your change

```bash
claude plugin validate .
bash engine/setup.sh "$PWD" ~/kutuhal-data/tts
export NARR_HOME=~/kutuhal-data/tts
PY=~/kutuhal-data/venv/bin/python
$PY engine/narrate.py demo/job.json demo
$PY engine/render.py demo still 0.6 2.6 5.5 10
$PY engine/render.py demo all
```

If you change a package version, update `requirements.txt` and test a full setup again.

Look at `demo/still.jpg` and `demo/sheet.jpg`, and watch `demo/final.mp4`. If you changed `characters.py`, look at every character, because one change can affect them all.

## Add a character

Add one line to `CAST` in `engine/characters.py`, and one line of keywords to `ROLES`. Draw the character in several poses and moods, and put the picture in your pull request. Avoid stereotypes: show women as engineers, men cooking and older people using phones.

## Add an example

Create a folder in `examples/` with `job.json`, `scenes.py`, `sound.py` and a `FACTS.md`. Every number and claim in the video needs a line in `FACTS.md` with a source or a calculation. Do not include rendered videos, so the download stays small. `everyone-jumps` is the one exception.

## Open a pull request

Say what changed, why, and what you tested on which system. Add a before and after picture for anything visible. By contributing, you agree to share your work under this project's [licence](LICENSE).

Please be kind and patient with each other. Many people here are trying GitHub for the first time.
