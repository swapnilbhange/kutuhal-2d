# Script

### 4.1 Shape of a 60-second script

| Part | Time | Job | Example |
|---|---|---|---|
| Hook | 0–4 s | The question plus a twist | "Why is the sky blue, but the sunset red? It's the same sunlight." |
| Wrong guess | 4–9 s | Say what most people think, then deny it | "You'd think the skin just soaks up water. But that's not the main reason." |
| Mechanism | 9–30 s | Three or four short cause-and-effect steps | "The ground stops. Nothing else does." |
| Scale | 30–42 s | One number turned into something physical | "A billion steps takes you to the Moon, and almost all the way back." |
| Twist | 42–52 s | A second surprise | "On Mars, it's flipped." |
| Question | 52–60 s | Something viewers can answer about themselves | "How many hours did you sleep last night?" |

### 4.2 Rules

- About **150 words for 60 seconds**. The voice runs at 160 to 190 words a minute, plus pauses.
- One idea per sentence. Keep most sentences under 14 words.
- Write numbers as words ("twelve percent"), because the voice reads them more reliably. Show digits on screen.
- Turn every big number into a body, a journey, a bag of rice or a lifetime.
- For an Indian audience add lakh and crore on screen, and use places people know.
- Pauses: 0.6 s between linked sentences, 0.8–1.0 s before a turn, 2.2 s at the end.
- Avoid lines that go out of date. "The week before last" was wrong on some weekdays, so it became "less than two weeks back".
- Mark uncertainty in the script itself: "the best guess is", "in one test", "for most people".
- End with a question that needs no expertise. Avoid questions that dare people to do something risky.

### 4.3 `job.json`

```json
{
  "voice": "am_michael", "speed": 1.05, "lead": 0.25, "tail": 2.4,
  "segments": [
    { "text": "How big is a billion? Much bigger than it feels.", "pause": 0.7 },
    { "text": "Let's count in seconds.", "pause": 0.6 }
  ]
}
```
