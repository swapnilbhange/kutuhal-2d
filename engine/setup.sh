#!/usr/bin/env bash
# setup.sh <plugin_root> <model_dir> : prepares everything once. Safe to run again: it downloads only what is missing.
# Python packages go in a private environment next to the models (<model_dir>/../venv), so nothing else on the computer changes.
set -euo pipefail
ROOT="$1"; MODELS="$2"; mkdir -p "$ROOT/fonts" "$MODELS"; ROOT="$(cd "$ROOT" && pwd)"; MODELS="$(cd "$MODELS" && pwd)"
VENV="$(dirname "$MODELS")/venv"; PY="$VENV/bin/python"
for tool in python3 ffmpeg ffprobe curl tar; do command -v "$tool" >/dev/null || { echo "$tool is missing: install it first"; exit 1; }; done
python3 -c 'import sys; sys.exit(not (3, 12) <= sys.version_info[:2] <= (3, 13))' || { echo "Python 3.12 or 3.13 is needed, this is $(python3 -V)"; exit 1; }
sha() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
# fetch <url> <file> <sha256> : a file gets its real name only when it is complete and correct
fetch() {
  curl -fL --retry 3 -sS -o "$2.part" "$1"
  [ "$(sha "$2.part")" = "$3" ] || { rm -f "$2.part"; echo "checksum mismatch: $1"; exit 1; }
  mv "$2.part" "$2"
}
if ! cmp -s "$ROOT/requirements.txt" "$VENV/installed.txt"; then
  echo "installing Python packages"
  python3 -m venv "$VENV" || { echo "could not create a Python environment (on Debian or Ubuntu: apt install python3-venv)"; exit 1; }
  "$PY" -m pip install -q --disable-pip-version-check -r "$ROOT/requirements.txt"
  cp "$ROOT/requirements.txt" "$VENV/installed.txt"
fi
"$PY" -c "import cairocffi" 2>/dev/null || { echo "the cairo library is missing (Debian or Ubuntu: apt install libcairo2, macOS: brew install cairo)"; exit 1; }
"$PY" -c "from PIL import features; assert features.check('raqm')" 2>/dev/null || { echo "Pillow has no Raqm support, which Hindi and Marathi text needs (Debian or Ubuntu: apt install libfribidi0)"; exit 1; }
if [ ! -s "$ROOT/fonts/DevaTitle.ttf" ]; then                  # the plugin ships its fonts; this only repairs a missing folder
  command -v npm >/dev/null || { echo "npm is missing and the fonts folder is empty: install npm or restore fonts/"; exit 1; }
  D=$(mktemp -d); cd "$D"
  for p in big-shoulders-display@0.2.3 dm-sans@0.4.2 noto-sans-devanagari@0.4.2; do n="${p%@*}"; npm pack --silent "@expo-google-fonts/$p" >/dev/null; mkdir "$n"; tar xzf expo-google-fonts-"$n"-*.tgz -C "$n"; done
  cp "$(find big-shoulders-display -name 'BigShouldersDisplay_900Black.ttf')" "$ROOT/fonts/Title.ttf"
  cp "$(find dm-sans -name 'DMSans_700Bold.ttf')" "$ROOT/fonts/Body.ttf"
  cp "$(find noto-sans-devanagari -name 'NotoSansDevanagari_700Bold.ttf')" "$ROOT/fonts/Deva.ttf"
  cp "$(find noto-sans-devanagari -name 'NotoSansDevanagari_900Black.ttf')" "$ROOT/fonts/DevaTitle.ttf"
fi
cd "$MODELS"; K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s kokoro-v1.0.onnx ] || { echo "downloading the voice model"; fetch "$K/kokoro-v1.0.onnx" kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5; }
[ -s voices-v1.0.bin ] || fetch "$K/voices-v1.0.bin" voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
N=sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
if [ ! -s "$N/complete" ]; then
  echo "downloading the word-timing model (about 460 MB)"
  fetch "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$N.tar.bz2" "$N.tar.bz2" 6fc4426b54aa549a0019b8a75b8dea59164e71790a37ac56a045ad57f915f714
  tar xjf "$N.tar.bz2"; echo ok > "$N/complete"; rm "$N.tar.bz2"
fi
echo "ready"
