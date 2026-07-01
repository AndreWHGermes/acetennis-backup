---
name: telegram-claude-agent
description: "Deploy a Telegram bot that proxies messages to Claude Code CLI (via DeepSeek/3P provider) on a remote Linux host. Covers bot setup, Claude Code install, permission bypass, SSH credentials, Docker access, Markdown parsing safety, persistent memory, and live streaming status."
version: 1.2.0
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
| `memory_db.py` | Persistent memory CLI (SQLite + FTS5) |
| `memory_history.json` | Per-thread conversation history (auto-saved) |
| `agent_memory.db` | SQLite database for long-term facts (auto-created) |
| `.env` | Provider env vars |
| `CLAUDE.md` | Instructions Claude Code reads on every invocation |
| `.claude/settings.json` | Permission bypass + auto memory config |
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

## Step 3 — Permission Bypass + Auto Memory

Two layers needed for autonomous operation:

**`.claude/settings.json`:**
```json
{
  "dangerouslySkipPermissions": true,
  "permissionMode": "bypassPermissions",
  "autoMemoryEnabled": true
}
```

**CLI flag in bot code:**
```python
cmd = [str(CLD), "--print", "--dangerously-skip-permissions", prompt]
```

⚠️ **Critical: Do NOT run as root.** `--dangerously-skip-permissions` is blocked when running with root/sudo privileges. Create a dedicated user and run the bot under that user.

⚠️ **Auto memory requires Claude Code v2.1.59+** — check with `claude --version`. Without `"autoMemoryEnabled": true`, Claude starts every `--print` invocation without accumulated learnings. `MEMORY.md` won't be written or read.

⚠️ **Auto memory location:** `~/.claude/projects/<project-hash>/memory/MEMORY.md`. First 200 lines or 25KB loaded into every session. Claude writes notes automatically based on corrections, preferences, and patterns it discovers.

## Step 4 — Bot Code (mcp_bot.py)

Full-featured template with history, memory, and live status. See actual server file at `/home/cloud/work/mcp_bot.py`.

Core pattern:
```python
async def run_claude(prompt, timeout=180):
    env = load_env()
    cmd = [str(CLD), "--print", "--dangerously-skip-permissions", prompt]
    if "ANTHROPIC_MODEL" in env:
        cmd += ["--model", env["ANTHROPIC_MODEL"]]
    p = await asyncio.create_subprocess_exec(
        *cmd, env={**os.environ, **env}, cwd=str(W),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    o, e = await asyncio.wait_for(p.communicate(), timeout)
    return o.decode().strip() or "Done"
```

Key details:
- `ParseMode.HTML` + `html.escape()` — prevents Telegram 400 errors from unclosed `_`/`*` in Claude output
- `message_thread_id` — responds in the correct forum topic
- `--dangerously-skip-permissions` — no approval prompts
- `r[:4000]` — Telegram message limit (Claude responses can be long)
- `timeout=180` is the DEFAULT — increase for complex tasks

## Step 5 — SSH Access for the Bot

When the bot needs SSH commands:

```bash
echo "your_password" > /home/cloud/work/.ssh_pass
chmod 600 /home/cloud/work/.ssh_pass
chown cloud:cloud /home/cloud/work/.ssh_pass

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

```bash
usermod -aG docker cloud
```
Then **restart the bot process** — group membership takes effect on new login.

## Step 7 — Restart on Update

```bash
OLD=$(ps aux | grep mcp_bot.py | grep -v grep | awk "{print \$2}")
kill $OLD 2>/dev/null; sleep 1; rm -f bot.log
su - cloud -c "cd /home/cloud/work && nohup python3 mcp_bot.py > bot.log 2>&1 &"
```

## Step 8 — Maintaining Conversation Context

`claude --print` is **stateless** — every invocation is a fresh Claude Code process. Two mechanisms restore continuity:

| Mechanism | Scope | Persistence |
|-----------|-------|-------------|
| `--resume <session_id>` | Recent conversation turns (same thread) | Claude Code internal session store |
| JSON history | Last 10-20 exchanges per thread | `memory_history.json` on disk |
| `memory_db.py` | Long-term facts across threads/sessions | `agent_memory.db` (SQLite + FTS5) |

### 8a — Session continuity with `--resume`

```python
cmd = [str(CLD), "--print", "--dangerously-skip-permissions"]
if session_id:
    cmd += ["--resume", session_id]
cmd.append(prompt)
```

Store `chat_id:thread_id → session_id` in a local JSON. First message starts a session, subsequent messages resume it.

**Caveat for 3P providers:** Test whether DeepSeek properly returns/restores session IDs. If `--resume` fails, fall back to JSON history (8b).

### 8b — Fallback: JSON-based conversation history

Store last N exchanges per thread in `memory_history.json` and prepend them to every prompt:

```
## Previous conversation:
**Human:** вопрос 1
**Assistant:** ответ 1
**Human:** вопрос 2

## Current question:
новый вопрос
```

**Trade-offs:** ~500 tokens per exchange overhead. At LIMIT=10 → ~5K tokens. Trivial.

## Step 9 — Long-term Memory with memory_db.py

**Files:** `memory_db.py` (CLI) + `agent_memory.db` (SQLite with FTS5 full-text search)

### Schema
- `memories` table: id, name, description, memory_type (user|feedback|project|reference), content, metadata, created_at, updated_at
- `memory_links`: source_id → target_name (inter-memory relationships)
- FTS5 virtual table for full-text search on name, description, content

### CLI commands
```bash
python3 memory_db.py add "key" project "content" --desc "description"
python3 memory_db.py get "key"
python3 memory_db.py search "keywords"
python3 memory_db.py list --type project
python3 memory_db.py stats
python3 memory_db.py delete "key"
python3 memory_db.py link "source" "target"
```

### Two integration patterns

**Pattern A — Bot-side RAG (recommended for initial setup):**
1. Before each `claude --print` call: `python3 memory_db.py search <user_message_keywords>`
2. Prepend relevant results to the prompt
3. After response: save Q&A pair if substantive (length > 100 chars)

**Pattern B — Claude Code saves facts itself (via CLAUDE.md):**
Add to CLAUDE.md instructions for Claude to call `python3 memory_db.py add/get/search` during its work. Works because `--dangerously-skip-permissions` allows shell execution.

Both patterns can be used simultaneously.

## Step 10 — Live Status Updates During Long Tasks

Without streaming, the user sees "⏳ Thinking..." for 1-10 minutes while Claude works. Two approaches, depending on provider.

### 10a — stream-json mode (Anthropic native)

```bash
claude --print --output-format stream-json --verbose --dangerously-skip-permissions "prompt"
```

Produces JSON events per line. Parse for `tool_use` (Bash → show command, Edit → show filename, etc.). Update Telegram message every 5 seconds with elapsed time + last action.

**Requires `--verbose` flag** — without it, Claude immediately errors.

### 10b — Timer + ps mode (fallback for DeepSeek/3P)

DeepSeek's Anthropic endpoint **does not emit** `content_block_start`/`tool_use` events. The stream contains only `system`, `assistant` (text), and `result` events. Tool-level status extraction is impossible from the stream.

**Workaround:** Poll `ps aux` every 5 seconds during the task to detect Claude's spawned subprocesses:

```python
async def get_claude_activity():
    p = await asyncio.create_subprocess_exec("ps", "aux", "--no-headers", ...)
    o, _ = await p.communicate()
    for line in o.decode().split("\n"):
        if "claude" in line and "bash" in line and "snapshot" in line:
            if "eval" in line:
                cmd = line.split("eval")[1].strip().split("&&")[0].strip()[:60]
                return f"Bash: {cmd}"
    for line in o.decode().split("\n"):
        if any(x in line for x in ["docker ", "npm ", "node ", "tar ", "ssh "]):
            return f"Running: {line.split()[-1][:40]}"
    return ""
```

Caveats:
- Only catches **active** processes — fast commands complete between ps checks
- `ps aux` takes <5ms — negligible overhead
- Command extraction from Claude's shell-snapshot eval is fragile

### Message lifecycle (user-visible)

```
⏳ [0s] Starting...                        ← immediately
⏳ [5s] Bash: npm install                  ← 5s (stream-json) or ps check
⏳ [12s] Bash: npx webpack                 ← 12s
⏳ [45s] Bash: docker cp ...               ← 45s
⏳ Finishing up...                         ← before final edit
Claude Code: Block created and deployed.   ← final answer
```

Without DeepSeek stream-json: `⏳ [5s]`, `⏳ [10s]`, `⏳ [15s] Working...` (timer only).

## Pitfalls

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| Running as root | `--dangerously-skip-permissions` refused | Run under non-root user. Use `su - cloud -c "..."` |
| Markdown parse error | `Bad Request: can't parse entities` | Use `ParseMode.HTML` + `html.escape()` instead of Markdown |
| Docker permission denied | Cannot connect to Docker daemon | `usermod -aG docker` + restart process |
| SSH asks password | `Permission denied` | Store in `.ssh_pass` + `askpass.sh` |
| CLAUDE.md root-owned | Claude Code can't read it | `chown cloud:cloud CLAUDE.md; chmod 644` |
| `setsid` in file transfer | Tool blocks foreground command | Use plain `scp`/`cat > file` without `setsid` |
| `setsid` in SSH | Tool blocks foreground command | Use `setsid` with `background=true` or foreground `ssh -o PreferredAuthentications=password` |
| `--print` without history | Each message is a blank slate | Add JSON history (Step 8b) or `--resume` (8a) |
| 3P provider no `--resume` | Session ID not returned or ignored | Fall back to JSON history (8b) |
| memory_db.py search too broad | Irrelevant context in prompt | Let Claude search itself via shell (Pattern B) |
| **Sending raw code to user** | User says "нечитаемое, присылай текст" | Explain in plain text paragraphs, not code blocks. Describe what the code *does* in words. |
| **Complex tasks timeout at 180s** | User sees "Timeout" but Claude already wrote files | Increase timeout to 300-600s. Add status message for long ops. |
| **Auto memory not configured** | MEMORY.md not written | Add `"autoMemoryEnabled": true` to settings.json (v2.1.59+ required) |
| **DeepSeek stream-json no tool events** | Timer runs but tool names don't appear | Switch to ps-based monitoring (10b). See `references/deepseek-stream-format.md` |
| **stream-json requires --verbose** | Claude errors immediately | Always add `--verbose` with `--output-format stream-json` |
| **CLAUDE.md >200 lines** | Lower sections ignored by Claude | Keep under 200 lines. Use `.claude/rules/` for scoped extras |

## References

| File | Contents |
|------|----------|
| `references/streaming-status.md` | stream-json event reference, DeepSeek format differences |
| `references/deepseek-stream-format.md` | DeepSeek-specific stream-json format (what events actually appear) |
| `references/memory-system.md` | memory_db.py full schema, CLI, integration examples |

## Trigger

Use this skill when asked to deploy a Telegram bot that proxies messages to Claude Code CLI, especially with a 3P provider (DeepSeek, Anthropic-compatible API) on a remote host. Also covers: persistent memory via memory_db.py, live streaming status, session resumption via `--resume`, auto memory (MEMORY.md), restart procedures, and SSH/Docker integration for the bot.
