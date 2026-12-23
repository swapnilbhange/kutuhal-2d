---
name: reel-cast
description: Picks, customises or adds 2D characters for a Kutuhal 2D Reel, and shows them on a character sheet. Use when the user wants different characters, clothes, ages, expressions or a new recurring character.
---

Read `${CLAUDE_PLUGIN_ROOT}/references/characters.md`.
The rig is `${CLAUDE_PLUGIN_ROOT}/engine/characters.py`. Run it with `"${CLAUDE_PLUGIN_DATA}/venv/bin/python"`; if that is missing, run the setup command from the make-2d-reel skill first.
1. Run `suggest(script)` for a first guess, then judge it against the story. Keyword matching is only a hint.
2. Customise with a JSON override. Do not edit the rig for a change that a field already covers.
3. Draw the chosen characters in the poses and moods they need, view the picture, then show it to the user.
4. Save custom characters in the project's `cast.json` so they stay the same in the next video.
