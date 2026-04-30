import subprocess
from pathlib import Path


def sample_frames(video_path: Path, workdir: Path) -> list[dict]:
    """Extract 1 frame every 5 seconds at 512px width using ffmpeg."""
    video_id = video_path.stem
    frames_dir = workdir / "frames" / video_id
    frames_dir.mkdir(parents=True, exist_ok=True)

    pattern = str(frames_dir / "frame_%05d.jpg")

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(video_path),
            "-vf", "fps=1/5,scale=512:-1",
            "-q:v", "5",
            pattern,
        ],
        capture_output=True,
        check=True,
    )

    frame_files = sorted(frames_dir.glob("frame_*.jpg"))
    results = []
    for i, fp in enumerate(frame_files):
        results.append({
            "timestamp": round(i * 5.0, 2),
            "path": str(fp.resolve()),
        })

    return results
