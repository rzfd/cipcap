import re
from pathlib import Path

import yt_dlp

YOUTUBE_RE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:youtube\.com/(?:watch\?v=|shorts/)|youtu\.be/)([a-zA-Z0-9_-]{11})"
)
TIKTOK_RE = re.compile(
    r"(?:https?://)?(?:www\.|vm\.)?tiktok\.com/(?:@[\w.-]+/video/)?(\w+)"
)


def extract_video_id(url: str) -> str:
    m = YOUTUBE_RE.search(url)
    if m:
        return m.group(1)
    m = TIKTOK_RE.search(url)
    if m:
        return m.group(1)
    return url.split("/")[-1].split("?")[0][:20] or "video"


def download(url: str, workdir: Path) -> Path:
    workdir.mkdir(parents=True, exist_ok=True)
    video_id = extract_video_id(url)
    output_path = workdir / f"{video_id}.mp4"

    if output_path.exists():
        return output_path

    ydl_opts = {
        "format": "best[ext=mp4][height<=720]/best[height<=720]/best",
        "outtmpl": str(output_path),
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return output_path
