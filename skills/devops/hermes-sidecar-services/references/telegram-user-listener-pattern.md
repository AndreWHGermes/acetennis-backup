# Telegram User-Account Listener Pattern

**Session:** 2026-06-13
**Context:** Real-time listener for @AndreStair (Telethon user account, ID: 7694722003)

## Architecture

Two-process pipe pattern:

```
andre_listener.py                  andre_reactor.py
┌─────────────────────┐  stdin    ┌──────────────────────┐
│ Telethon client     │ ──JSON──→ │ Event handler        │
│ @events.NewMessage  │   pipe    │ FULL_ACCESS_USERS    │
│ Health :8770        │           │ → reply voice/text   │
└─────────────────────┘           │ → notify @AndreWH    │
                                  │ → save memory (JSON) │
                                  └──────────────────────┘
```

## How to Launch

```bash
cd /opt/data
exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_listener.py 2>&1 \
  | exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_reactor.py 2>&1
```

Or via helper script:
```bash
bash /opt/data/scripts/start-andre-listener.sh
```

## Health Check

```bash
curl http://127.0.0.1:8770
# → {"status": "running", "latest_events": [...], "events_count": N}
```

## Component Files

| File | Purpose |
|------|---------|
| `/opt/data/scripts/andre_listener.py` | Telethon client with `events.NewMessage` handler. Health HTTP server on :8770. Outputs JSON lines to stdout |
| `/opt/data/scripts/andre_reactor.py` | Reads JSON lines from stdin. Decides action based on sender_id → FULL_ACCESS_USERS dict. Maintains lightweight memory |
| `/opt/data/scripts/start-andre-listener.sh` | nohup launcher with PID file |
| `/opt/data/andre_stair_memory/{user_id}.json` | Per-user conversation history (JSON array of {role, user_name, text, timestamp}) |

## FULL_ACCESS_USERS Dict (reactor.py)

Users who get automatic replies. Others get forwarded to Andrey:

```python
FULL_ACCESS_USERS = {
    432117799: "Фёдор Капитонов",
    655646373: "Любовь Рабочий",
}
```

## Reply Strategy

The reactor:
1. Loads conversation history from JSON memory (last 6 exchanges)
2. Builds a contextual reply:
   - First message from user → detailed intro of capabilities
   - Follow-up → contextual acknowledgement
   - Voice-only message (no text) → request to write text
3. Generates a voice reply via Piper TTS (`/opt/hermes/.venv/bin/piper --model /opt/data/cache/piper-voices/ru_RU-irina-medium.onnx`)
4. Sends as `voice_note=True` via Telethon
5. Saves both user message and assistant reply to memory
6. Notifies Andrey (ID 399924132) about the conversation with exchange count

## Lightweight Memory (JSON File)

Each user has a JSON file at `/opt/data/andre_stair_memory/{user_id}.json`:

```json
[
  {"role": "user", "user_name": "Фёдор Капитонов", "text": "Привет", "timestamp": "..."},
  {"role": "assistant", "user_name": "Ассистент", "text": "Привет, Фёдор!...", "timestamp": "..."}
]
```

- Keeps last 12 entries (6 exchanges) — older entries pruned automatically
- Used at runtime to compose contextual replies (is this first contact? follow-up?)
- No search or session_history tool — just sequential context window
- Memory directory created automatically; no search interface yet

## Session Lock Pitfall

**Problem:** Telethon's SQLite session file (`telegram_user_andrey` without `.session` extension) is locked while the listener runs. Any parallel `TelegramClient()` instance connecting will fail with `sqlite3.OperationalError: database is locked`.

**Fix:** Kill listener processes first before running ad-hoc Telethon commands:
```bash
pkill -9 -f andre_listener; pkill -9 -f andre_reactor; sleep 1
# Run ad-hoc command, then restart listener
```

The listener also holds a lock on the `.session` file via Telethon's SQLite storage. Even `kill -9` may leave a `.session-journal` file. Clean it with:
```bash
rm -f /opt/data/telegram_user_andrey.session-journal 2>/dev/null
```

## Adding a New Full-Access User

1. Add user ID + name to `FULL_ACCESS_USERS` dict in `andre_reactor.py`
2. Optionally customize the reply text per user (in `build_reply()` function)
3. Restart listener: `bash /opt/data/scripts/start-andre-listener.sh`

## Future: Claude Code Integration

If Claude Code needs to send messages through @AndreStair, it should:
- Write message to a notification file → reactor reads and sends via Telethon
- OR POST to the health endpoint with a command payload (extend listener)

Current implementation does NOT support this yet — reactor only reacts to incoming messages.
