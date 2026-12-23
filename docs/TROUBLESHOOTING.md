# Troubleshooting

Most problems happen during setup. Copy the exact message to Claude and ask it to help, or look for it here.

## Setup

### `Python 3.12 or 3.13 is needed`

Run `python3 --version`. Install Python 3.12 or 3.13, make sure `python3` points to it, and start Claude Code again from that terminal. See [Installing](INSTALL.md).

### `could not create a Python environment`

On Ubuntu or Debian, run `sudo apt install python3-venv`, then ask Claude to run the setup again.

### `ffmpeg is missing: install it first`

Install ffmpeg with `sudo apt install ffmpeg` or `brew install ffmpeg`, then ask Claude to continue.

### `npm is missing and the fonts folder is empty`

This appears only when the font files are missing from the plugin's `fonts` folder. Download the plugin again, or install npm with `sudo apt install npm` or `brew install node`.

### `the cairo library is missing`

On Linux, run `sudo apt install libcairo2`. On a Mac, see the next entry.

### Mac: cairo or fribidi is not found

*Not tested.* On Apple silicon, Homebrew installs into `/opt/homebrew`, and some Python programs do not look there.

1. Use Homebrew's Python 3.13, not the Python that came with the Mac, as shown in [Installing](INSTALL.md#mac).
2. If that is not enough, link the two libraries to a place that is searched:

   ```bash
   sudo mkdir -p /usr/local/lib
   sudo ln -s /opt/homebrew/lib/libcairo.2.dylib /usr/local/lib/
   sudo ln -s /opt/homebrew/lib/libfribidi.dylib /usr/local/lib/
   ```

### `checksum mismatch`

A downloaded file was damaged or has changed. The setup deletes it for you, so run the setup again. If it keeps happening, open an issue.

### A download stopped half way

Run the setup again. It keeps what is complete and downloads only what is missing.

### A download is refused

The setup needs PyPI and GitHub. A work or school network, or a limited Claude environment, may block them. Try another network, or run Claude Code on your own computer.

## The plugin

### Claude does not use the plugin

- Say "2D reel" in your request, or type `/kutuhal-2d:make-2d-reel`.
- Run `/reload-plugins`, then check that the plugin is on in `/plugin`.
- Another video plugin may answer instead. Naming this one settles it.

## Voice

### Lines marked `CHECK`

Speech recognition heard something different from the script. Listen to that line. Differences such as `28,000` for "twenty-eight thousand", `kilometer` for "kilometre", or `T` for "tea" are harmless.

### A name is pronounced wrongly

Ask Claude to fix it, or add its sounds to `job.json`:

```json
"ipa": { "Ganpat": "ɡˈʌnpət" }
```

### `segment 3 has no "word" #0`

The script changed, but a scene or a sound still waits for the old word. The number is the sentence, counted from 0. Change the word in `scenes.py` or `sound.py`.

## Picture

### Hindi or Marathi letters look broken or separated

fribidi is missing. This should print `True True`:

```bash
~/.claude/plugins/data/kutuhal-2d-kutuhal/venv/bin/python -c "from PIL import features; print(features.check('raqm'), features.check('fribidi'))"
```

If it does not, run `sudo apt install libfribidi0`. On a Mac, see [Mac: cairo or fribidi is not found](#mac-cairo-or-fribidi-is-not-found).

### `cannot open resource`

The font files are missing from the plugin's `fonts` folder. Run the setup again. It fetches them with npm.

### Rendering is slow

It uses every processor core. The 45-second sample took 29 seconds on a 4-core Linux machine. Look at still pictures first, so that you render in full only once.

## Sound

### `no effect "…"`

The name is wrong. The message lists every valid name.

### `voice must be 48 kHz`

You replaced `voice.wav` with your own recording. Convert it first with `ffmpeg -i mine.wav -ar 48000 voice.wav`. The captions still follow the old timings in `voice.json`, so they will not match a different reading.

## Still stuck

Open an issue with your system, your Python version, what you asked for and the full message. Remove anything private first.
