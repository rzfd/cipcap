# AI Video Auto-Cutter

A Dockerized web app that takes a YouTube or TikTok URL and a natural-language prompt, then automatically generates a highlight reel. It uses Claude CLI (headless mode) for intelligent segment scoring — no API key required, just a logged-in Claude CLI on the host.

## One-time host setup

The container reuses your host's Claude CLI credentials via a bind-mounted `~/.claude` directory. This means **no API key is needed** — authentication is handled by the CLI's existing session.

```bash
# 1. Install Node.js (if not already installed)
#    macOS: brew install node
#    Ubuntu: curl -fsSL https://deb.nodesource.com/setup_20.x | sudo bash - && sudo apt install nodejs

# 2. Install Claude CLI
npm install -g @anthropic-ai/claude-code

# 3. Log in (one-time, opens browser)
claude login

# 4. Verify it works
claude -p "say hi"

# 5. Export credentials for Docker (macOS — uses Keychain)
security find-generic-password -s "Claude Code-credentials" -w > ~/.claude/.credentials.json
```

**Why step 5?** On macOS, the CLI stores OAuth tokens in the system Keychain. Docker (Linux) can't access the macOS Keychain, so we export the credentials to a file that the CLI's Linux fallback reads from (`~/.claude/.credentials.json`). This file is bind-mounted into the container automatically.

On **Linux hosts**, this step is usually not needed since the CLI already stores credentials in a file.

## Run

```bash
docker compose up
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

## How it works

```
┌──────────────────────────────────────────────────────────┐
│                    Streamlit Web UI                        │
│  URL input → Prompt input → Mode select → Generate btn   │
└──────────────────────┬───────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────┐
│                   Orchestrator                             │
├──────────────┬───────────────┬───────────────────────────┤
│  yt-dlp      │ faster-whisper│  ffmpeg (frame sampler)    │
│  download    │ transcribe    │  1 frame / 5s @ 512px     │
└──────┬───────┴───────┬───────┴───────────┬───────────────┘
       │               │                   │
       ▼               ▼                   ▼
┌──────────────────────────────────────────────────────────┐
│              Claude CLI  (subprocess.run)                  │
│  Reads: CLAUDE.md + skills + agents                       │
│  Returns: JSON array of scored segments                   │
└──────────────────────┬───────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────┐
│              ffmpeg (cut + concat)                         │
│  Clips winning segments → concatenates → highlight.mp4    │
└──────────────────────────────────────────────────────────┘
```

## Customizing AI behavior

The AI scoring logic is controlled by markdown files that are **bind-mounted** into the container:

| File | Purpose |
|------|---------|
| `CLAUDE.md` | Master routing + output schema |
| `.claude/skills/segment-scoring/SKILL.md` | Audio transcript scoring rubric |
| `.claude/skills/visual-scoring/SKILL.md` | Visual frame scoring rubric |
| `.claude/agents/highlight-picker.md` | Merge logic for combined mode |

Edit these files on the host — changes take effect on the next pipeline run, no rebuild needed.

## Troubleshooting

### `claude: not found`
The Claude CLI isn't installed inside the container. Rebuild with `docker compose build --no-cache`.

### Authentication errors
Make sure `claude -p "hi"` works on your **host**. The container bind-mounts `~/.claude` — if your host session expired, re-run `claude login`.

### ffmpeg codec issues
Some videos use codecs that don't support stream copying. The pipeline automatically falls back to re-encoding with libx264/aac, but this is slower.

### Large video timeouts
The Claude CLI call has a 600-second timeout. For very long videos (>2 hours), the transcript/frame list may exceed context limits. Try:
- Trimming the video URL with `&t=` parameters
- Using a more specific prompt to narrow scoring

### Container can't access network
yt-dlp needs internet access to download videos. Ensure your Docker network configuration allows outbound HTTPS.

## Legal note

Downloading copyrighted videos for personal use may be acceptable in some jurisdictions, but redistributing cut clips can violate platform Terms of Service and copyright law. Do not ship this as a SaaS or redistribute generated clips without understanding the legal implications.
