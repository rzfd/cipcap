import subprocess
from pathlib import Path


def render(segments: list[dict], video_path: Path, workdir: Path) -> Path:
    """Cut and concatenate highlight segments using ffmpeg."""
    clips_dir = workdir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    clip_paths = []

    for i, seg in enumerate(segments):
        clip_path = clips_dir / f"clip_{i:03d}.mp4"
        clip_paths.append(clip_path)

        cmd = [
            "ffmpeg", "-y",
            "-ss", str(seg["start"]),
            "-to", str(seg["end"]),
            "-i", str(video_path),
            "-c", "copy",
            str(clip_path),
        ]

        result = subprocess.run(cmd, capture_output=True)

        if result.returncode != 0:
            # Fall back to re-encode on codec copy failure
            cmd_reencode = [
                "ffmpeg", "-y",
                "-ss", str(seg["start"]),
                "-to", str(seg["end"]),
                "-i", str(video_path),
                "-c:v", "libx264", "-preset", "fast",
                "-c:a", "aac",
                str(clip_path),
            ]
            subprocess.run(cmd_reencode, capture_output=True, check=True)

    # Concatenate clips
    concat_file = clips_dir / "concat.txt"
    with open(concat_file, "w") as f:
        for cp in clip_paths:
            f.write(f"file '{cp.resolve()}'\n")

    output_path = workdir / f"{video_path.stem}_highlights.mp4"

    concat_cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(output_path),
    ]

    result = subprocess.run(concat_cmd, capture_output=True)

    if result.returncode != 0:
        # Fall back to re-encode concat
        concat_cmd_reencode = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_file),
            "-c:v", "libx264", "-preset", "fast",
            "-c:a", "aac",
            str(output_path),
        ]
        subprocess.run(concat_cmd_reencode, capture_output=True, check=True)

    return output_path
