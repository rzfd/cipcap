---
name: segment-scoring
description: Score audio transcript segments 1-10 against a user prompt
---

# Segment Scoring Skill

You score transcript segments against the user's prompt on a 1–10 scale.

## Input

You receive transcript segments as:
```json
[{"id": int, "start": float, "end": float, "text": "string"}]
```

And a `user_prompt` describing what the user wants to find.

## Scoring Rubric

| Score | Meaning |
|-------|---------|
| 9–10  | Strong match + self-contained moment (works as a standalone clip) |
| 7–8   | Good match, clearly relevant to the prompt |
| 5–6   | Adjacent / tangentially related |
| 1–4   | Filler, off-topic, or unusable as a clip |

## Reward Signals (boost score)

- Punchlines, payoffs, or emotional peaks
- Hooks in the first 3 seconds of a segment
- Complete thoughts or self-contained anecdotes
- High energy, laughter triggers, surprising statements

## Penalty Signals (reduce score)

- "As I said", "like I mentioned" — back-references
- Mid-sentence cuts (segment starts/ends mid-thought)
- Repetition of previously scored content
- Filler words dominating the segment ("um", "uh", "you know")

## Grouping

If consecutive segments together form a stronger moment, merge them into one
entry with the combined start/end times and a single score for the group.
Minimum segment duration: 2 seconds.

## Output

Return strict JSON array only — no fences, no prose:

```
[{"start": float, "end": float, "score": int, "reason": "string (≤12 words)"}]
```

Sort by score descending. Return top 10.
