# What has been tested

Checked on 23 December 2026. Please correct this page when you test something new.

## Tested on one machine

Ubuntu 24.04, Python 3.13.18, 4 processor cores, no graphics card.

- `setup.sh`, started with an empty data folder, ended with `ready`. A second run downloaded nothing.
- The [12-second demo](../demo) and the 45-second [thunder sample](../examples/thunder-and-lightning) ran from voice to finished video. Speech recognition heard the words of the script, apart from spelling differences.
- The loudest effect measured -8.0 dBFS in both, which is the target.
- The 59-second [everyone jumps sample](../examples/everyone-jumps) ran the same way. Speech recognition heard every line of the script in the finished video.
- All 97 sounds exported without failing.
- A wrong character field was rejected with a clear message.
- `claude plugin validate` passed, and the plugin installed from a copy on disk.

The exact package versions are in [`requirements.txt`](../requirements.txt).

## Not tested

- Mac, at all
- Windows, at all, with or without WSL
- Python 3.12
- The exact `apt install` line in the Linux steps. The test machine already had those tools.
- The Claude app and Cowork
- Installing from GitHub, because nothing is published yet
- Asking Claude for a video in plain words with the plugin installed, and whether it picks the right skill. The engine was run directly.

## Known limits

- **The `fire` and `rain` background sounds have sharp peaks.** They distort if you export them as separate files. Inside a video the mixer limits them.
- **Nobody has listened to every sound yet.** `clap`, `footstep`, `snore`, `heartbeat` and `fire` are stylised, not lifelike.

## Guesses to confirm before publishing

- The GitHub address `swapnilbhange/kutuhal-2d`
- The marketplace name `kutuhal`
- The MIT licence
