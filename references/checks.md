# Checks before delivery

**Stills (before rendering)**

- [ ] No title is cut off or wider than 928 px
- [ ] No text overlaps a face, a prop or other text
- [ ] The scene makes sense with the sound off
- [ ] Faces match the emotion
- [ ] The number on screen equals the number spoken
- [ ] First, middle and last moment of each scene were viewed, not only the middle

**Final file**

- [ ] Decodes with no errors; 1080 × 1920; 30 fps; length matches the voice
- [ ] The printed effects peak is between -8.3 and -8.0 dBFS
- [ ] Loudness between −15.5 and −13.5 LUFS, peak below −1 dB
- [ ] Speech recognition on the **final mix** still hears every line
- [ ] Contact sheet viewed; no blank or repeated frames
- [ ] Every claim is in the facts table
- [ ] A person has listened once. Software cannot judge taste.

# Mistakes we made, so the plugin does not

| What went wrong | Cause | Rule now |
|---|---|---|
| Surprised faces looked slightly angry | brow sign reversed in the old character | fixed in the new rig; check faces at 600 px |
| Characters looked as if they were squatting | leg bones too long for the stance | bone length now follows the distance |
| Titles ran off the screen | size guessed | `heading()` shrinks to fit |
| Snow and confetti fell in diagonal lines | sequential fake-random positions | seeded random table |
| Sun drawn inside the atmosphere | scale chosen for looks | check the geometry, not only the look |
| Light changed colour before entering the air | same | attach the colour to the path inside the air |
| "Venus's day is longer than its year" was half true | two meanings of "day" | define the term, then compute both |
| A label showed the wrong time at 0 s | text not linked to the counter | derive labels from the same variable |
| A distance was wrong by a unit | mixed units | keep SI units, convert only when drawing |
| The sound script crashed | a variable replaced the note function | sounds are called by name, not by formula |
| Texture download was refused | rate limit | ship or cache small textures |
| Sleeping body poked through the blanket | drawn whole | clip hidden parts |
| Thuds were inaudible on phones | energy only at 50–80 Hz | harmonics added above 230 Hz |
| Effects drifted from -8 dB | loudness step moved the whole mix | effects are kept outside that step |
| One ambience vanished after an edit | a text replacement cut too much | rebuild from the guide and render the demo after every engine change |
| Preview grid did not update | frame count not a multiple of the columns | `still` now pads the grid |
