---
name: hermes-context-diagnostics
description: Diagnose and repair Hermes Agent context/memory loss — why it "forgets" conversation history, doesn't resume sessions, or loses track mid-conversation. Covers gateway logs, session cache, state.db corruption, OOM/resource limits, and session reset policies.
---

# Hermes Context Diagnostics

## When to use this skill

Load this skill when the user reports that Hermes:
- **"Не помнит контекст разговора"** / "теряет память" — forgets what was discussed
- **"Не понимает, о чём мы говорили"** — doesn't understand conversation flow
- **Session doesn't resume** after a break — starts fresh each time
- **Context is lost mid-conversation** — model forgets earlier parts of the same session
- **Strange model behavior** — the model itself says "контекст предыдущего шага потерялся"

## User FAQ: the "gateway shutdown" notification

If the user sees a system message like:

```
[System note: Your previous turn in this session was interrupted by a gateway shutdown. The conversation history below is intact. ...]
```

And asks "что это такое?" or "почему оно вылезает?", explain:

**Что это:** Мой контейнер (Hermes gateway) перезапустился. Это как если бы компьютер, на котором я работаю, перезагрузили. Я — программа, и иногда мой процесс завершается и запускается снова.

**Почему это происходит:**
- **Самая частая причина — OOM (нехватка памяти).** Я генерирую длинные ответы и вызываю много инструментов, и со временем процесс растёт в памяти. Если система заканчивает память, она убивает мой процесс.
- **Плановый перезапуск** (upgrade, config change)
- **Cron перезагрузка сервера** (если настроена принудительная перезагрузка каждые N часов)

**Что при этом теряется:**
- "Короткая память" — последние ~минуту диалога, которая была только в оперативной памяти
- Но **не переживай**: весь диалог сохраняется в базу данных. Когда я возвращаюсь, я читаю историю из базы и продолжаю разговор с того же места

**Что делать:**
- **Ничего** — диалог продолжается автоматически. Я вижу всю историю и отвечаю как ни в чём не бывало
- Если я всё-таки что-то забыл — просто напомни, я прочитаю предыдущие сообщения из базы

## When NOT to load this skill

Do NOT load this skill when the user asks about:
- **Memory** (the `memory` tool or memory providers) — this skill is about conversation context, not saved facts
- **Session search** (finding past conversations) — use `session_search` tool directly

## Investigation checklist

### Step 1: Check gateway logs for cache eviction

```bash
grep -i 'cache.*evict\|idle.*TTL\|evicted.*session' /opt/data/logs/gateway.log
```

**What to look for:**
```
Agent cache idle-TTL evict: session=agent:main:telegram:dm:399924132 (idle=3677s)
```

**If you see this:** The agent session was evicted from cache after ~1 hour of inactivity. When the user returns, a new session is created with no history. **This is the most common cause of "lost context".**

**Fix:** Increase `_AGENT_CACHE_IDLE_TTL_SECS` in `/opt/hermes/gateway/run.py`:

```python
# Before (1 hour — default):
_AGENT_CACHE_IDLE_TTL_SECS = 3600.0

# After (24 hours):
_AGENT_CACHE_IDLE_TTL_SECS = 86400.0  # evict agents idle for >24h
```

After changing, restart gateway: `/opt/hermes/.venv/bin/hermes gateway restart`

### Step 2: Check state.db health

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
print('Integrity:', conn.execute('PRAGMA integrity_check;').fetchone()[0])
print('Journal:', conn.execute('PRAGMA journal_mode;').fetchone()[0])
conn.close()
"
```

**What to look for:**
- `Integrity: ok` — good
- `Integrity: database disk image is malformed` — corrupted! Needs repair
- `Journal: delete` — change to WAL for crash safety

**Fix — repair + switch to WAL:**

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
conn.execute('PRAGMA journal_mode=WAL;')  # crash-safe mode
conn.execute('VACUUM;')                   # rebuild + reclaim space
print('Integrity:', conn.execute('PRAGMA integrity_check;').fetchone()[0])
conn.close()
"
```

**Symptoms of corruption in logs:**
```
SQLite session store not available: database disk image is malformed
UNIQUE constraint failed: sessions.title
```

### Step 3: Check gateway restart frequency

```bash
grep 'signal=SIGTERM.*s6-supervise' /opt/data/logs/gateway.log | wc -l
grep 'signal=SIGTERM.*s6-supervise' /opt/data/logs/gateway.log
```

**What to look for:**
- Multiple SIGTERM signals per day → gateway is crashing/restarting
- Each restart evicts all cached sessions

**Common causes of gateway crashes:**
1. **OOM (Out of Memory)** — gateway grows over time (memory leak). Check Docker memory limits.
2. **Cron shutdown** — `0 */4 * * * /sbin/shutdown -r now` reboots the server every 4 hours
3. **Docker restart policy** — verify: `docker inspect <container> --format='{{.HostConfig.RestartPolicy}}'`

**Fix — OOM protection:**
```bash
# On Docker host — set memory limit
docker update --memory=1g --memory-swap=2g hermes

# Make persistent with @reboot script
cat > /opt/hermes/apply-memory-limit.sh << 'EOF'
#!/bin/bash
docker update --memory=1g --memory-swap=2g hermes 2>&1
EOF
chmod +x /opt/hermes/apply-memory-limit.sh
(crontab -l 2>/dev/null; echo '@reboot /bin/bash /opt/hermes/apply-memory-limit.sh') | crontab -
```

**Fix — stop automatic reboots:**
```bash
crontab -l | grep -v 'shutdown -r' | crontab -
```

### Step 4: Check session reset policy

The gateway has a `SessionResetPolicy` dataclass that controls when sessions auto-reset. **This is NOT configurable via config.yaml** — it's hardcoded in `gateway/config.py`.

**Code reference** — `gateway/config.py`, `SessionResetPolicy` dataclass:

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `mode` | `"both"` | Reset trigger: daily, idle, both, or none |
| `idle_minutes` | `1440` | Idle timeout before reset (24h) |
| `at_hour` | `4` | Daily reset hour (4 AM local) |

**Default mode is `"both"`**: resets daily at 4 AM OR after 24h of inactivity. Both defaults are generous — **the real bottleneck is the agent cache TTL (Step 1)**, not this policy.

**To verify the policy doesn't need changing:**
Check that idle_minutes is ≥1440 (24h). If so, the policy is fine — the cache was the bottleneck.

The actual reset logic is in `gateway/session.py` → `_should_reset()`. It's called from `get_or_create_session()` which first checks for `resume_pending` (restart recovery) before evaluating the reset policy.

### Step 5: Verify session count

Check how many Telegram sessions exist in the database:

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
rows = conn.execute('SELECT id, source, user_id, started_at, title, message_count FROM sessions WHERE source=\"telegram\" ORDER BY started_at DESC').fetchall()
print(f'Telegram sessions: {len(rows)}')
for r in rows:
    print(f'  {r[0][:25]}... | user={r[2]} | msgs={r[5]} | title={r[4]}')
conn.close()
"
```

**Normal:** 1-3 Telegram sessions (current + recent)
**Suspicious:** 10+ sessions for the same user — gateway is creating new sessions each time instead of resuming

### Step 5.5: Check for unlinked sessions (user_id=None)

If the current session has `user_id=None`, memory/per-user config may not load:

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
rows = conn.execute('SELECT id, user_id, source, title FROM sessions WHERE user_id IS NULL ORDER BY started_at DESC').fetchall()
print(f'Sessions with user_id=None: {len(rows)}')
for r in rows:
    print(f'  {r[0][:25]}... | user={r[1]} | src={r[2]} | title={r[3]}')
conn.close()
"
```

**Normal:** 0 sessions with None (all sessions linked to a user).
**Suspicious:** 1+ sessions with None — gateway may have created sessions before user identity was resolved (common after crash recovery). This usually self-heals after a gateway restart.

### Step 6: Check for the model losing context

Sometimes the problem is the model itself, not the session infrastructure. Symptoms:
- Model says \"контекст предыдущего шага потерялся\" in its response
- Response doesn't reference earlier parts of the conversation
- Tool call chains get confused about which task they're working on

**Check in state.db:**
```bash
python3 -c \"
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
sid = 'CURRENT_SESSION_ID'
rows = conn.execute('SELECT id, role, substr(content,1,200), timestamp FROM messages WHERE session_id=? AND content LIKE \\\"%контекст%\\\" ORDER BY id', (sid,)).fetchall()
for r in rows:
    print(f'  msg {r[0]} ({r[1]}): {r[2]}')
conn.close()
\"

**Possible causes:**
- Model has small context window (e.g. DeepSeek v4 series: ~128K tokens)
- Context compression is too aggressive: check `compression` section in config.yaml
- Model doesn't handle long tool-call chains well

**Mitigations:**
- Switch to a model with larger context window (Gemini 1M, Claude 200K)
- Reduce `threshold` in compression config (default: 0.50 → 0.30 compresses less aggressively)
- Increase `protect_last_n` (default: 20 → keep more recent messages intact)

## Pitfalls & gotchas

### Config changes don't affect running agent sessions

Changing `config.yaml` or `.env` does NOT take effect in an already-running Telegram/Discord agent session — even after gateway restart. The agent process that handles a specific chat was spawned with the old config and caches it.

**The fix:** The user (or you after explaining) needs to send `/reset` in the chat OR wait for the session to naturally expire (idle TTL). A gateway restart only affects NEW sessions, not existing ones.

**Affected settings:**
- `auxiliary.vision.*` — model, provider, base_url changes
- Env vars like `AUXILIARY_VISION_MODEL` — read from `os.getenv()` once at session/tool start
- `compression.*` settings

**Workaround:** For vision/provider config, also set env vars in `.env` AND restart the gateway, THEN ask user to send `/reset` or send a new message from a fresh session.

### Env vars vs config.yaml confusion

Some auxiliary tools read settings from **both** `config.yaml` AND env vars:
- `vision_analyze` reads `AUXILIARY_VISION_MODEL` from env (line 1110 of vision_tools.py)
- `browser_vision` reads from `auxiliary.vision` in config AND `AUXILIARY_VISION_MODEL` env var

**Rule of thumb:** Always set BOTH the config AND the env var when configuring auxiliary features. The env var takes precedence at the tool level, the config takes precedence at the LLM routing level.

```bash
# Set both for reliable vision configuration:
echo 'AUXILIARY_VISION_PROVIDER=google' >> .env
echo 'AUXILIARY_VISION_MODEL=gemini-2.0-flash' >> .env
hermes config set auxiliary.vision.provider google
hermes config set auxiliary.vision.model gemini-2.0-flash
```

### "models/deepseek-v4-pro is not found for API version v1beta"

This specific error means: **the running agent session has stale config cache.** The `vision_analyze` tool loaded the provider (e.g. "gemini") from the NEW config, but the model name (e.g. "deepseek-v4-pro") from the OLD cached config. 

**Fix:** Send `/reset` in the chat to start a fresh session with the new config. Don't just restart gateway — the chat agent process is separate.

### load_config() caching

`load_config()` caches on config file's (mtime_ns, size). Changes to config.yaml should invalidate the cache, but the running agent's Python process might hold old references. When debugging config not taking effect:
```python
from hermes_cli.config import load_config
cfg = load_config()
print(cfg.get('auxiliary', {}).get('vision'))
# Verify this matches what's in config.yaml
```

### Gateway restart ≠ session restart

`hermes gateway restart` restarts the HTTP/websocket listener, but **existing agent sessions that were processing a user message may continue with cached state**. Even after restart, a Telegram user's ongoing conversation may still use old settings.

**Full restart sequence for config changes:**
1. Update config.yaml + .env
2. `hermes gateway restart`
3. User sends `/reset` in the conversation, OR starts a new conversation after idle-TTL expires


Sometimes the problem is the model itself, not the session infrastructure. Symptoms:
- Model says "контекст предыдущего шага потерялся" in its response
- Response doesn't reference earlier parts of the conversation
- Tool call chains get confused about which task they're working on

**Check in state.db:**
```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
sid = 'CURRENT_SESSION_ID'
rows = conn.execute('SELECT id, role, substr(content,1,200), timestamp FROM messages WHERE session_id=? AND content LIKE \"%контекст%\" ORDER BY id', (sid,)).fetchall()
for r in rows:
    print(f'  msg {r[0]} ({r[1]}): {r[2]}')
conn.close()
"
```

**Possible causes:**
- Model has small context window (e.g. DeepSeek v4 series: ~128K tokens)
- Context compression is too aggressive: check `compression` section in config.yaml
- Model doesn't handle long tool-call chains well

**Mitigations:**
- Switch to a model with larger context window (Gemini 1M, Claude 200K)
- Reduce `threshold` in compression config (default: 0.50 → 0.30 compresses less aggressively)
- Increase `protect_last_n` (default: 20 → keep more recent messages intact)

## Complete fix checklist

When a user reports "Hermes не помнит контекст":

1. ✅ Check gateway logs for cache eviction (Step 1)
2. ✅ Check state.db integrity (Step 2)
3. ✅ Check gateway restart frequency / OOM / cron reboots (Step 3)
4. ✅ Check session reset policy (Step 4)
5. ✅ Check session count in DB (Step 5)
6. ✅ Check for model-level context loss (Step 6)
7. ✅ Check for unlinked user sessions (Step 5.5)
8. ✅ Restart gateway after all fixes: `hermes gateway restart`

## Related skills

- `system-audit` — broader systematic verification of multi-agent system health
- `linux-memory-diagnostics` — RAM diagnostics on Linux (when OOM is suspected)
- `hermes-s6-container-supervision` — s6 supervision tree, gateway crash loops
- `image-processing-setup-and-fallback` — vision provider setup (if context loss is about vision)
- `hermes-backup` — state.db backup and recovery
- `hermes-extension-patterns` — multi-profile agent systems

## References

- `references/state-db-recovery.md` — full recovery procedure for corrupted state.db including backup/rollback
