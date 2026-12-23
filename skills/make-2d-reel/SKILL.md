---
name: make-2d-reel
description: Makes a finished 9:16 narrated flat 2D explainer video (Instagram Reel or YouTube Short) from a topic, question or script, with drawn characters, original music, sound effects and word-by-word captions. Use when the user asks for a 2D Reel, a 2D explainer, an animated fact video, or gives a curious question as a video topic. Not for 3D, stick figures, or animating a photo.
---

# Make a 2D Reel

Work in a new project folder, never inside the plugin. Engine: `${CLAUDE_PLUGIN_ROOT}/engine`.

1. **Setup.** Safe to repeat: it downloads only what is missing, about 1.5 GB on disk the first time. Run it whenever the Python path below does not exist. `bash "${CLAUDE_PLUGIN_ROOT}/engine/setup.sh" "${CLAUDE_PLUGIN_ROOT}" "${CLAUDE_PLUGIN_DATA}/tts"`
2. **Facts.** Search for every number, date and causal claim. Compute what can be computed. Drop or soften what cannot be supported.
3. **Script.** Read `${CLAUDE_PLUGIN_ROOT}/references/script.md`. Write `job.json`: 8 to 11 segments, about 150 words for 60 seconds.
4. **Voice.** `NARR_HOME="${CLAUDE_PLUGIN_DATA}/tts" "${CLAUDE_PLUGIN_DATA}/venv/bin/python" "${CLAUDE_PLUGIN_ROOT}/engine/narrate.py" job.json .` Read every CHECK line.
5. **Cast.** Read `${CLAUDE_PLUGIN_ROOT}/references/characters.md`. Choose 1 to 3 characters from the script.
6. **Scenes.** Read `${CLAUDE_PLUGIN_ROOT}/references/style.md`, `motion.md` and `scenes.md` in the same folder. Write `scenes.py` with one function per segment, `frame` and `DUR`.
7. **Look.** `"${CLAUDE_PLUGIN_DATA}/venv/bin/python" "${CLAUDE_PLUGIN_ROOT}/engine/render.py" . still t1 t2 ...` with two moments per scene. View `still.jpg`. Fix. Repeat until clean.
8. **Sound.** Read `${CLAUDE_PLUGIN_ROOT}/references/sound.md`. Write `sound.py` with `build(mix)`.
9. **Render once.** `"${CLAUDE_PLUGIN_DATA}/venv/bin/python" "${CLAUDE_PLUGIN_ROOT}/engine/render.py" . all`
10. **Check.** Follow `${CLAUDE_PLUGIN_ROOT}/references/checks.md`. View `sheet.jpg`. If one scene is wrong, re-render only its chunks, then `join` and `check`.
11. **Deliver** the MP4, a facts table with sources, honest notes, a ready-to-paste caption and one next topic.

Never render in full before step 7 is clean. Never state a fact in the video that is not in the facts table.
