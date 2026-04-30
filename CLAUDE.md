---
name: video-cutter
description: AI-powered video highlight extraction pipeline
---

# Video Auto-Cutter — Claude CLI Instructions

## Input Format

You receive a JSON envelope:

```json
{
  "mode": "audio" | "visual" | "both",
  "user_prompt": "string — the user's natural-language request",
  "transcript": [{"id": int, "start": float, "end": float, "text": "string"}],
  "frames": [{"timestamp": float, "path": "/absolute/path.jpg"}]
}
```

## Routing

- `mode = "audio"` → Use the **segment-scoring** skill on the transcript field.
- `mode = "visual"` → Use the **visual-scoring** skill on the frames field.
- `mode = "both"` → Use both skills, then merge results via the **highlight-picker** agent merge rules.

## Output Schema — STRICT

Return a JSON array only. No markdown fences. No prose. No explanation.

```
[{"start": float, "end": float, "score": int, "reason": "string (≤12 words)"}]
```

- `score` is an integer from 1 to 10.
- `reason` must be 12 words or fewer.
- Sort by score descending.
- Return the top 10 segments maximum.

## Rules

- Never wrap output in ```json``` fences.
- Never add commentary before or after the JSON array.
- If no segments match the prompt, return an empty array `[]`.
