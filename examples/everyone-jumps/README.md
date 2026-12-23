# Sample: what if everyone on Earth jumped at once?

A 59-second video with eleven scenes. Meera, Kabir and a very large crowd jump together, and the planet has feelings about it.

[![The jump scene](images/preview.gif)](everyone-jumps.mp4)

**[Watch the video with sound](everyone-jumps.mp4)** (1080 × 1920, 8.6 MB)

| Characters | Props |
|---|---|
| ![Characters in this video](images/video-cast-sheet.png) | ![Props in this video](images/props-sheet.png) |

![Pictures from the whole video](images/contact-sheet.jpg)

## Files

| File | What it is |
|---|---|
| `everyone-jumps.mp4`, `everyone-jumps.srt` | The finished video and its subtitles |
| `job.json` | The script and voice settings |
| `scenes.py` | The pictures, including the planet, crowd, India Gate, car and auto-rickshaw |
| `sound.py` | The music and effects |
| `FACTS.md` | A source or calculation for every claim |
| `make_images.py` | Draws the character sheets, props sheet, stills and covers |
| `images/` | The cover, one still from each scene, the sheets and the preview |

## Make it yourself

Copy this folder and follow [Run the tools yourself](../../docs/USAGE.md#run-the-tools-yourself). To draw the images again after the voice is made, run this from the repository folder:

```bash
$PY examples/everyone-jumps/make_images.py ~/my-video ~/my-images
```
