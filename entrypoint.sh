#!/bin/bash
set -e

# Ensure .claude.json config exists
if [ ! -f /root/.claude.json ]; then
    BACKUP=$(ls -t /root/.claude/backups/.claude.json.backup.* 2>/dev/null | head -1)
    if [ -n "$BACKUP" ]; then
        cp "$BACKUP" /root/.claude.json
        echo "[entrypoint] Restored .claude.json from backup"
    fi
fi

# Ensure credentials file exists (CLI reads from ~/.claude/.credentials.json on Linux)
if [ ! -f /root/.claude/.credentials.json ]; then
    echo "[entrypoint] WARNING: /root/.claude/.credentials.json not found"
    echo "[entrypoint] Run on host: security find-generic-password -s 'Claude Code-credentials' -w > ~/.claude/.credentials.json"
fi

exec "$@"
