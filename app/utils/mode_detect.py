from typing import Literal

VISUAL_WORDS = {
    "wears", "wearing", "shows", "showing", "looks", "color", "colour",
    "scene", "appears", "visible", "outfit", "costume", "background",
    "setting", "frame", "image", "picture", "red", "blue", "green",
    "spider-man", "suit", "mask",
}

AUDIO_WORDS = {
    "says", "said", "talks", "talking", "mentions", "joke", "jokes",
    "punchline", "funniest", "funny", "explains", "argues", "story",
    "quote", "laugh",
}


def detect_mode(prompt: str) -> Literal["audio", "visual", "both"]:
    p = prompt.lower()
    has_visual = any(w in p for w in VISUAL_WORDS)
    has_audio = any(w in p for w in AUDIO_WORDS)
    if has_visual and has_audio:
        return "both"
    if has_visual:
        return "visual"
    return "audio"
