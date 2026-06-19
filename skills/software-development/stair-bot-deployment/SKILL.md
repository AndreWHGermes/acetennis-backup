---
name: stair-bot-deployment
description: "Use when starting, stopping, restarting, checking logs, or verifying the Stair Bot (@Stairsmaster_bot). Covers lifecycle management, health checks, and debugging bot processes."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [stair-bot, deployment, bot-lifecycle, health-check]
    related_skills: [stair-design, nginx-cloudflare-setup]
---

# Stair Bot — Deployment & Lifecycle

## Overview

Bot lifecycle management for @Stairsmaster_bot. Always follow this exact procedure — conflicting processes are the #1 source of runtime bugs.

## When to Use

- Starting the bot after code changes
- Stopping/killing old bot processes before restart
- Checking bot health and logs
- Debugging "bot not responding" issues

## Bot Lifecycle

### ⚠️ Golden Rule: Kill before start
Old bot processes hang and silently conflict with new ones. Always kill first.

### 1. Stop all bot processes
```bash
pkill -f "main.py" 2>/dev/null; sleep 1
```
Verify:
```bash
pgrep -f "main.py" || echo "No bot processes running"
```

### 2. Start the bot (background)
```bash
cd /opt/data/stair_bot && nohup uv run python3 main.py > /var/log/stairsmaster.log 2>&1 &
```
Save the PID for later:
```bash
echo $!
```

### 3. Health check — wait and verify
```bash
sleep 3
pgrep -f "main.py" && echo "Bot running" || echo "Bot died!"
```

### 4. Check logs for errors
```bash
tail -20 /var/log/stairsmaster.log
```

Expected output:
```
2024-... INFO: Запуск бота...
2024-... INFO: Starting polling
2024-... INFO: Polling started
```

If you see `ImportError`, `SyntaxError`, or exception trace in first 5 lines → bot will die within seconds.

## Quick Command (one-liner restart)
```bash
pkill -f "main.py" 2>/dev/null; sleep 1; cd /opt/data/stair_bot && nohup uv run python3 main.py > /var/log/stairsmaster.log 2>&1 & sleep 3; tail -5 /var/log/stairsmaster.log
```

## Health Check (without starting)
```bash
pgrep -f "main.py" && echo "✅ Bot running (PID: $(pgrep -f 'main.py'))" || echo "❌ Bot NOT running"
```

## Log Analysis
```bash
# Last 20 lines (quick check)
tail -20 /var/log/stairsmaster.log

# Last errors
grep -i "error\|exception\|traceback\|failed" /var/log/stairsmaster.log | tail -10

# Watch logs in real time (if debugging)
tail -f /var/log/stairsmaster.log  # Ctrl+C to exit
```

## Common Pitfalls

1. **Starting without killing old process** — polling conflicts, bot hangs silently. Always kill first.

2. **Broken code invisible on start** — bot starts, then crashes on first /start command. Check log tail for 5+ seconds after start.

3. **uv run python3 vs python3** — must use `uv run python3` because system venv is PEP 668 blocked. `python3 main.py` will fail with "externally managed".

4. **Log not updating** — log file might be open in tail from another session. Use `cat` instead of `tail -f` for one-shot checks.

## Verification Checklist

- [ ] `pkill -f "main.py"` ran before start
- [ ] `pgrep -f "main.py"` returns a PID after start
- [ ] `tail -5 /var/log/stairsmaster.log` shows "Polling started"
- [ ] No traceback/ImportError in logs
- [ ] Bot responds in Telegram
