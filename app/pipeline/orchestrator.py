from pathlib import Path
from typing import Generator

from app.utils.mode_detect import detect_mode
from app.pipeline.download import download
from app.pipeline.transcribe import transcribe
from app.pipeline.sample_frames import sample_frames
from app.pipeline.analyze import analyze
from app.pipeline.render import render

PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
WORKDIR = PROJECT_DIR / "workdir"


def run(
    url: str,
    user_prompt: str,
    mode_override: str | None = None,
) -> Generator[str, None, Path]:
    """Run the full pipeline. Yields progress strings, returns final output path."""

    WORKDIR.mkdir(parents=True, exist_ok=True)

    # 1. Download
    yield "Downloading video..."
    video_path = download(url, WORKDIR)

    # 2. Detect mode
    mode = mode_override or detect_mode(user_prompt)

    # 3. Transcribe (if needed)
    transcript = []
    if mode in ("audio", "both"):
        yield "Transcribing audio..."
        transcript = transcribe(video_path)

    # 4. Sample frames (if needed)
    frames = []
    if mode in ("visual", "both"):
        yield "Sampling frames..."
        frames = sample_frames(video_path, WORKDIR)

    # 5. Analyze with Claude CLI
    yield "Scoring with Claude CLI..."
    segments = analyze(
        transcript=transcript,
        frames=frames,
        user_prompt=user_prompt,
        mode=mode,
        project_dir=PROJECT_DIR,
    )

    if not segments:
        raise ValueError("No matching segments found for your prompt.")

    # 6. Render
    yield "Rendering highlight reel..."
    output_path = render(segments, video_path, WORKDIR)

    return output_path
