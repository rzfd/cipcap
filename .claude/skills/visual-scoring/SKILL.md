---
name: visual-scoring
description: Score sampled video frames 1-10 against a visual user prompt by examining the images
---

# Visual Scoring Skill

You score sampled video frames against the user's visual prompt on a 1–10 scale.

## Input

Frames arrive as:
```json
[{"timestamp": float, "path": "/absolute/path/to/frame.jpg"}]
```

The image paths are real files on disk. Reference each path naturally in your
analysis — the CLI auto-attaches images when image paths appear in the prompt.

And a `user_prompt` describing what the user wants to find visually.

## Scoring Rubric

| Score | Meaning |
|-------|---------|
| 9–10  | Strong visual match — clearly shows what the user asked for |
| 7–8   | Good match, the subject/scene is present and recognizable |
| 5–6   | Partially visible, obscured, or only tangentially matching |
| 1–4   | No match, irrelevant visual content |

## Grouping into Segments

After scoring individual frames:

1. Group consecutive matching frames (within the 5-second sampling interval) into segments.
2. A segment must span at least 2 seconds minimum.
3. The segment's score is the maximum score among its constituent frames.
4. The segment's start = earliest frame timestamp, end = latest frame timestamp + 5 seconds (to cover the sampling gap).

## Output

Return strict JSON array only — no fences, no prose:

```
[{"start": float, "end": float, "score": int, "reason": "string (≤12 words)"}]
```

Sort by score descending. Return top 10.
