---
name: telegram-claude-agent
description: "Deploy a Telegram bot that proxies messages to Claude Code CLI (via DeepSeek/3P provider) on a remote Linux host. Covers bot setup, Claude Code install, permission bypass, SSH credentials, Docker access, and Markdown parsing safety."
version: 1.0.0
author: Hermes Agent
---

# Telegram → Claude Code Proxy Bot

Deploy an autonomous Telegram bot (`@CCMCP_bot`-style) that receives messages in forum topics, passes them to `claude --print` via a 3P provider (DeepSeek, etc.), and returns the response to the same topic.

## Component Files

All live under a working directory (e.g. `/home/cloud/work/`):

| File | Purpose |
|------|---------|
| `mcp_bot.py` | aiogram bot — polls Telegram, spawns `claude --print` |
| `bot.token` | Telegram BotFather token (chmod 400) |
| `.env` | Provider env vars: `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_MODEL` |
| `CLAUDE.md` | Instructions Claude Code reads on every invocation |
| `.claude/settings.json` | Permission bypass config |
| `.ssh_pass` | SSH password for host access (chmod 600) |
| `askpass.sh` | Script that reads `.ssh_pass` for `SSH_ASKPASS` |

## Step 1 — Install Claude Code CLI

```bash
npm init -y
npm install @anthropic-ai/claude-code
# Binary: node_modules/.bin/claude
```

## Step 2 — Configure 3P Provider (.env)

```bash
ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
ANTHROPIC_AUTH_TOKEN=sk-...
ANTHROPIC_MODEL=deepseek-v4-flash
CLAUDE_CODE_SUBAGENT_MODEL=deepseek-v4-flash
CLAUDE_CODE_EFFORT_LEVEL=max
NODE_OPTIONS=--max-old-space-size=1024
```

## Step 3 — Permission Bypass

Claude Code asks for confirmation on file/system operations. Two layers needed:

**`.claude/settings.json`:**
```json
{
  "dangerouslySkipPermissions": true,
  "permissionMode": "bypassPermissions"
}
```

**CLI flag in bot code:**
```python
cmd = [str(CLD), "--print", "--dangerously-skip-permissions", prompt]
```

⚠️ **Critical: Do NOT run as root.** `--dangerously-skip-permissions` is blocked when running with root/sudo privileges. Create a dedicated user and run the bot under that user.

## Step 4 — Bot Code (mcp_bot.py)

```python
#!/usr/bin/env python3
import html, asyncio, subprocess, os, sys, logging
from pathlib import Path
from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

W = Path("/home/cloud/work")
TOK = W / "bot.token"
CLD = W / "node_modules/.bin/claude"

# Use HTML parse mode — Markdown breaks on _, *, ` in Claude output
bot = Bot(token=TOK.read_text().strip(),
          default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

def esc(text):
    return html.escape(text, quote=False)

async def run_claude(prompt, timeout=180):
    env = {}  # load from .env
    cmd = [str(CLD), "--print", "--dangerously-skip-permissions", prompt]
    # ...
    o, e = await asyncio.wait_for(p.communicate(), timeout)
    return o.decode().strip()

@dp.message()
async def h(msg: types.Message):
    if not msg.text or msg.text.startswith("/") or (msg.from_user and msg.from_user.is_bot):
        return
    s = await msg.reply("⏳ Thinking...")
    r = await run_claude(msg.text)
    kw = {"message_thread_id": msg.message_thread_id} if msg.message_thread_id else {}
    await s.edit_text(f"🤖 <b>Claude Code:</b>\n\n{esc(r[:4000])}", **kw)
```

Key details:
- `ParseMode.HTML` + `html.escape()` — prevents Telegram 400 errors from unclosed `_`/`*` in Claude output
- `message_thread_id` — responds in the correct forum topic
- `--dangerously-skip-permissions` — no approval prompts
- `r[:4000]` — Telegram message limit

## Step 5 — SSH Access for the Bot

When the bot needs to SSH to the host (e.g. for Docker commands):

```bash
# Store password
echo "your_password" > /home/cloud/work/.ssh_pass
chmod 600 /home/cloud/work/.ssh_pass
chown cloud:cloud /home/cloud/work/.ssh_pass

# Askpass script
cat > /home/cloud/work/askpass.sh << 'EOF'
#!/bin/sh
cat /home/cloud/work/.ssh_pass
EOF
chmod 700 /home/cloud/work/askpass.sh
chown cloud:cloud /home/cloud/work/askpass.sh
```

Usage in CLAUDE.md:
```bash
export SSH_ASKPASS=/home/cloud/work/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0
setsid ssh -o StrictHostKeyChecking=no root@host "command"
```

## Step 6 — Docker Access

If the bot needs Docker access:
```bash
usermod -aG docker cloud
```
Then **restart the bot process** — group membership takes effect on new login.

## Step 7 — Restart on Update

```bash
OLD=$(ps aux | grep mcp_bot.py | grep -v grep | awk "{print \$2}")
kill $OLD 2>/dev/null
sleep 1
rm -f bot.log
su - cloud -c "cd /home/cloud/work && nohup python3 mcp_bot.py > bot.log 2>&1 &"
```

## Pitfalls

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| Running as root | `--dangerously-skip-permissions` refused | Run under non-root user |
| Markdown parse error | `Bad Request: can't parse entities` | Use `ParseMode.HTML` + `html.escape()` |
| Docker permission denied | Cannot connect to Docker daemon | `usermod -aG docker` + restart process |
| SSH asks password | `Permission denied` | Store in `.ssh_pass` + `askpass.sh` |
| CLAUDE.md root-owned | Claude Code can't read it | `chown cloud:cloud CLAUDE.md; chmod 644` |
| `setsid` in scp | Tool blocks foreground command | Use plain `scp` without `setsid` |
| `setsid` in SSH | Tool blocks foreground command | Use `setsid` with `background=true` or use foreground `ssh -o PreferredAuthentications=password` |

## Trigger

Use this skill when asked to deploy a Telegram bot that proxies messages to Claude Code CLI, especially with a 3P provider (DeepSeek, Anthropic-compatible API) on a remote host. Also covers adding Claude Code access to Docker/SSH resources.
