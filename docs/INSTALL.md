# Installing

| System | Status |
|---|---|
| Linux (Ubuntu 24.04) | Engine install and full video render tested |
| Mac | **Not tested** |
| Windows, through WSL | **Not tested on Windows.** Uses the tested Ubuntu steps inside Windows. |

## What you need

- [Claude Code](https://code.claude.com/docs/en/setup), signed in
- **Python 3.12 or 3.13.** Python 3.14 does not work, because the voice package `kokoro-onnx` 0.6.1 does not support it. Python 3.13 is the version tested.
- ffmpeg, cairo and fribidi. The fonts are already in the plugin. npm is needed only if they go missing.
- About 2 GB of free space. The voice models and Python packages use 1.5 GB, and the setup needs some room to unpack.

You do not install any Python packages yourself. The plugin puts them in its own private folder, so nothing else on your computer changes.

Check your Python version first with `python3 --version`.

## Linux

For Ubuntu 24.04, which comes with Python 3.12:

```bash
sudo apt update
sudo apt install -y python3 python3-venv ffmpeg libcairo2 libfribidi0 curl bzip2
```

**Ubuntu 26.04 comes with Python 3.14, which does not work.** Install Python 3.13 another way and make sure `python3 --version` shows it in the terminal where you start Claude Code.

Now go to [Add the plugin](#add-the-plugin).

## Mac

*Not tested.* Install [Homebrew](https://brew.sh), then:

```bash
brew install python@3.13 ffmpeg cairo fribidi
export PATH="$(brew --prefix)/opt/python@3.13/libexec/bin:$PATH"
python3 --version
```

The last line should show 3.13. The `export` line lasts until you close the terminal, so add it to `~/.zshrc` to keep it.

Now go to [Add the plugin](#add-the-plugin).

## Windows

*Not tested.* Use WSL, which runs Ubuntu inside Windows. The setup script is a Linux shell script, and the drawing code needs cairo and fribidi, which are hard to install directly on Windows.

1. Open PowerShell as administrator and run the line below. Name the version, because plain `wsl --install` gives you Ubuntu 26.04 and Python 3.14.

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

2. Restart if asked. Open **Ubuntu 24.04** from the Start menu and choose a username and password.
3. In that Ubuntu window, [install Claude Code](https://code.claude.com/docs/en/setup) and follow the [Linux](#linux) steps. Start Claude Code from the Ubuntu window too, not from PowerShell.

To see your finished videos, run `explorer.exe .` in the video's folder. It opens in Windows Explorer.

## Add the plugin

Start Claude Code **from the same terminal**, in the folder where you want your videos:

```bash
mkdir -p ~/reels && cd ~/reels
claude
```

Then, inside Claude Code:

```text
/plugin marketplace add swapnilbhange/kutuhal-2d
/plugin install kutuhal-2d@kutuhal
```

To check, type `/kutuhal-2d` and look for `make-2d-reel`, `reel-cast` and `reel-sound`. If they are missing, run `/reload-plugins`.

### From a downloaded copy

```bash
git clone https://github.com/swapnilbhange/kutuhal-2d.git
claude --plugin-dir ./kutuhal-2d
```

This loads the plugin for one session only.

### Claude app and Cowork

*Not tested.* Open [Customize > Plugins](https://claude.ai/customize/plugins), choose **Add > Add marketplace** and enter `swapnilbhange/kutuhal-2d`. The plugin has to download packages from PyPI and GitHub, so it can fail where Claude's network access is limited. Claude Code on your own computer is the safer choice.

## First run

Your first video starts with a setup step that downloads the Python packages and about 840 MB of voice models. It took about a minute and a half on a fast connection and will take longer on most home connections. It ends with the word `ready`. Later videos skip it.

## Update or remove

```bash
claude plugin marketplace update kutuhal
claude plugin update kutuhal-2d@kutuhal
claude plugin uninstall kutuhal-2d@kutuhal
```

Uninstalling also deletes the voice models and Python packages by default. Your videos stay where you made them.
