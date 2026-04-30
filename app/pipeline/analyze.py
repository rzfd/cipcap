import json
import subprocess
from pathlib import Path


def analyze(
    transcript: list,
    frames: list,
    user_prompt: str,
    mode: str,
    project_dir: Path,
) -> list[dict]:
    """Calls the Claude CLI. NO Anthropic SDK. NO API key.
    Auth lives in ~/.claude/ (mounted into container)."""

    envelope = {
        "mode": mode,
        "user_prompt": user_prompt,
        "transcript": transcript if mode in ("audio", "both") else [],
        "frames": frames if mode in ("visual", "both") else [],
    }

    cli_prompt = (
        "You are the highlight-picker agent. Process this envelope per "
        "CLAUDE.md and return strict JSON only. "
        "No markdown fences, no explanation — just the JSON array.\n\n"
        f"ENVELOPE:\n{json.dumps(envelope)}"
    )

    # Try with --output-format json first
    result = subprocess.run(
        ["claude", "-p", cli_prompt, "--output-format", "json"],
        cwd=str(project_dir),
        capture_output=True,
        text=True,
        timeout=600,
    )

    # If --output-format json fails, retry without it
    if result.returncode != 0:
        result = subprocess.run(
            ["claude", "-p", cli_prompt],
            cwd=str(project_dir),
            capture_output=True,
            text=True,
            timeout=600,
        )

    if result.returncode != 0:
        error_detail = result.stderr.strip() or result.stdout.strip() or "(no output)"
        raise RuntimeError(
            f"claude CLI failed (exit code {result.returncode}):\n{error_detail}"
        )

    raw = result.stdout.strip()

    # Parse output — handles both structured JSON wrapper and raw text
    return _parse_cli_output(raw)


def _parse_cli_output(raw: str) -> list[dict]:
    """Parse Claude CLI output into a list of segment dicts."""
    # Try parsing as structured JSON (--output-format json wraps in {result: ...})
    try:
        outer = json.loads(raw)
        if isinstance(outer, list):
            return outer
        inner = outer.get("result", outer)
        if isinstance(inner, list):
            return inner
        if isinstance(inner, str):
            return _extract_json_array(inner)
    except (json.JSONDecodeError, TypeError):
        pass

    # Raw text output — extract JSON array
    return _extract_json_array(raw)


def _extract_json_array(text: str) -> list[dict]:
    """Extract a JSON array from text that may contain markdown fences or prose."""
    s = text.strip()

    # Strip markdown fences
    if s.startswith("```"):
        lines = s.split("\n")
        lines = lines[1:]  # remove opening fence
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()

    # Try direct parse
    try:
        parsed = json.loads(s)
        if isinstance(parsed, list):
            return parsed
    except json.JSONDecodeError:
        pass

    # Find the first [ ... ] block in the text
    start = s.find("[")
    end = s.rfind("]")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(s[start:end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not parse Claude CLI output as JSON array:\n{text[:500]}")
