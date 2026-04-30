from pathlib import Path


def transcribe(video_path: Path) -> list[dict]:
    """Transcribe audio using faster-whisper (lazy-imported for fast app boot)."""
    from faster_whisper import WhisperModel

    model = WhisperModel("base", compute_type="int8", device="cpu")
    segments, _ = model.transcribe(str(video_path), beam_size=3)

    results = []
    for i, seg in enumerate(segments):
        results.append({
            "id": i,
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
        })

    return results
