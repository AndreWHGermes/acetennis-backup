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
Session DB compression split failed — new session will NOT be indexed: database disk image is malformed
```

**Влияние compression split failure:** Даже если state.db частично работает (старые сессии доступны), сломанный `compression split` означает, что **новые сессии не индексируются** → session_search не находит новые разговоры. Также не работает сжатие контекста — сессии остаются ~1M токенов без ротации, что ведёт к OOM при продолжении диалога.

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
rows = conn.execute('SELECT id, role, substr(content,1,200), timestamp FROM messages WHERE session_id=? AND content LIKE \\\\\\\"%контекст%\\\\\\\" ORDER BY id', (sid,)).fetchall()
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
- Increase `protect_last_n` (default: 20 ---> keep more recent messages intact)

### Step 7: Check for provider authentication failure causing session reset

Sometimes the problem isn't the model *itself* but the **API provider rejecting the request**, which forces the gateway to kill the session and start fresh on a fallback model.

**Symptom:** User sees `"The model provider failed after retries"` followed by a new clean session with no context.

#### Investigation — SSH into host and check Docker logs

When Hermes runs in Docker and the error appears in a gateway session (Telegram/Discord), `docker` CLI may not be available from inside the container. SSH to the Docker host:

```bash
# If key-based auth is set up:
ssh root@<host-ip> "docker logs hermes --tail 80"

# Or with SSH_ASKPASS for password auth:
export SSH_ASKPASS=/tmp/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0
setsid ssh -o StrictHostKeyChecking=no -o PreferredAuthentications=password \
  root@<host-ip> "docker logs hermes --tail 80"
```

If in a terminal/CLI session with Docker access, check directly:

```bash
docker logs hermes --tail 80 2>&1
```

#### Reading the logs

Look for this pattern:

```
WARNING agent.conversation_loop: API call failed (attempt 1/3)
  error_type=AuthenticationError
  provider=deepseek base_url=https://api.deepseek.com model=deepseek-v4-flash
  summary=HTTP 401: Authentication Fails, Your api key: ****01b1 is invalid
ERROR agent.conversation_loop: Non-retryable client error:
  Error code: 401 - {'error': {'message': 'Authentication Fails, ...'}}
```

**Error type cheat sheet:**

| Log `error_type` | HTTP code | Meaning | Action |
|---|---|---|---|
| `AuthenticationError` | 401/403 | API key invalid/expired | Replace key — non-retryable |
| `RateLimitError` | 429 | Rate limited | Wait or add keys to pool |
| `TimeoutError` | — | Network timeout | Transient — retry |
| `InternalServerError` | 500 | Provider-side issue | Transient — retry |
| `BadRequestError` | 400 | Model/param wrong | Check model name |

**Key distinction:** `Non-retryable client error` (401, 403, 402) means the key is dead — gateway tries 3 times, same response each time. Only transient errors (500, timeout, rate_limit) benefit from retries.

**Effect:** Gateway exhausts 3 retries, then kills the agent session and spawns a new one on the fallback model chain. The user sees the error message and a fresh session with no context.

**Fix:** Get a valid API key. The error message includes the key prefix (`****01b1`) to identify which key needs replacing. Update in `.env` or `config.yaml`.

#### Side issue: Session DB corruption co-occurs

The `docker logs` output often reveals a separate problem alongside provider failure:

```
database disk image is malformed
```

This breaks context compression and session search indexing. Step 2 covers repair. The two issues often co-occur because an uncompressed large session (~1M tokens) keeps growing until OOM or provider timeout kills the agent.

### Step 8 (bonus): "models/deepseek-v4-pro is not found for API version v1beta"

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

## Complete fix checklist

When a user reports "Hermes не помнит контекст":

1. ✅ Check gateway logs for cache eviction (Step 1)
2. ✅ Check state.db integrity (Step 2)
3. ✅ Check gateway restart frequency / OOM / cron reboots (Step 3)
4. ✅ Check session reset policy (Step 4)
5. ✅ Check session count in DB (Step 5)
6. ✅ Check for model-level context loss (Step 6)
7. ✅ Check for provider authentication failure → session reset (Step 7)
8. ✅ Check for unlinked user sessions (Step 5.5)
9. ✅ Restart gateway after all fixes: `hermes gateway restart`

## Related skills

- `system-audit` — broader systematic verification of multi-agent system health
- `linux-memory-diagnostics` — RAM diagnostics on Linux (when OOM is suspected)
- `hermes-s6-container-supervision` — s6 supervision tree, gateway crash loops
- `image-processing-setup-and-fallback` — vision provider setup (if context loss is about vision)
- `hermes-backup` — state.db backup and recovery
- `hermes-extension-patterns` — multi-profile agent systems

## References

- `references/state-db-recovery.md` — full recovery procedure for corrupted state.db including backup/rollback
- `references/gateway-cache-eviction.md` — agent cache TTL and idle session eviction
- `references/rules-disappearing.md` — диагностика: почему установленные правила пропадают после сбоя модели