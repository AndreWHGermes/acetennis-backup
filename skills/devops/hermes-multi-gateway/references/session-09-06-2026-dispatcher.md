# Session 09-06-2026: Dispatcher Implementation

## Context

Built the dispatcher system because the user (Andrey/CEO) reported that:
1. Hermes was silent in supergroup topics when busy with CEO DMs
2. Team members (Fyodor, Misha, Linxuan) were getting no response and no status
3. The user wants **zero dead air** — if the topic can't be answered now, it must get "in queue" notification

## Key Discovery: `{}` is Falsy in Python

When sending a POST with an empty dict body:
```python
# BAD — {} evaluates to False
if data:  # False for {}!
    req.add_header("Content-Type", "application/json")

# GOOD
if data is not None:
    req.add_header("Content-Type", "application/json")
```

This caused `hermes_dispatcher.py free` to return 404 because Content-Type was missing.

## Architecture Decisions

### Why dispatcher as separate service (not built into gateway)
- Gateway shouldn't know about queue logic — it's an event pump
- Dispatcher is stateless HTTP — easy to restart, debug, replace
- Hermes calls dispatcher via CLI, not via gateway integration

### Why polling (not webhook)
- Gateway already uses long polling
- Adding webhook would require changing gateway config
- Polling every 5s is cheap (gateway log is local, no network)

### Why not a subagent for dispatching
- Subagents have LLM costs for a mechanical task
- Queue logic doesn't need AI — pure conditional checks
- Subagents can't access files Hermes needs (busy flag, queue files)

## File Layout

```
/opt/data/dispatcher/
├── dispatcher.py           # HTTP server on :8769
├── gateway_watcher.py      # polls gateway logs every 5s
├── hermes_dispatcher.py    # CLI interface for Hermes
├── start.sh                # cron @reboot launcher
└── config.json             # (optional) future config

/tmp/hermes_busy            # flag file with reason text
/tmp/hermes_queue.json       # queue array
/tmp/hermes_pending.json     # pending array
/tmp/dispatcher.log          # dispatcher events
/tmp/gateway_watcher_positions.json  # watcher state
```

## Dispatcher API

| Method | Path | Body | Response |
|--------|------|------|----------|
| GET | `/health` | — | `{status, hermes_busy, queue_length, pending_length}` |
| GET | `/queue` | — | `{queue[...], pending[...]}` |
| POST | `/incoming` | `{chat_id, topic_id, user_id, user_name, text}` | `{status: queued|pending, position}` |
| POST | `/busy` | `{reason}` | `{status: busy, reason}` |
| POST | `/free` | — | `{status: free, queue_length, pending_length, has_pending}` |
| POST | `/clear` | — | `{status: cleared}` |

## Testing Sequence Used

1. `/busy {"reason": "Отвечаю CEO"}`
2. `/incoming` × 3 (Fyodor, Misha, Linxuan)
3. Verify queue file has 3 items
4. Verify Telegram received "⏳" notification
5. `/free` → all 3 promoted to pending
6. Verify pending file has 3 items
7. `/clear` → all clean

## Cron @reboot

```bash
# dispatcher:
@reboot cd /opt/data/dispatcher && sleep 20 && python3 dispatcher.py 8769 > /dev/null 2>&1 &
# watcher:
@reboot sleep 25 && cd /opt/data/dispatcher && python3 gateway_watcher.py > /dev/null 2>&1 &
```

Sleep 20 ensures gateway is running before dispatcher starts polling its log.

## Session 09-06-2026 (update): Gateway Log Path Discovery

### Actual gateway log paths

The `log_paths` field in config.yaml does NOT match the actual log file locations:

| Gateway | Config path (doesn't exist) | Actual path |
|---------|---------------------------|-------------|
| Main (PID 134) | /opt/data/logs/gateways/default/ | **/opt/data/logs/gateway.log** |
| Office (PID 3670) | /opt/data/gateway-office/hermes.log | **/opt/data/gateway-office/logs/gateway.log** |

**Discovery method:** `find /opt/data -name "gateway.log" -type f 2>/dev/null`

### Watcher log format parsing

The gateway `inbound message` log format is:
```
2026-06-09 11:55:37,341 INFO gateway.run: inbound message: platform=telegram user=Lingjuan Li chat=-1003989022466 msg='你会做什么'
```

Key fields for watcher:
- `user=Lingjuan Li` — user name (first word after `user=`, may contain spaces)
- `chat=-1003989022466` — chat ID
- `msg='...'` — message text (single-quoted)

**Known limitation:** The gateway log does NOT include `thread_id` (topic ID) in the `inbound message` line. The topic ID appears only in the preceding `Flushing text batch` line:
```
[Telegram] Flushing text batch agent:main:telegram:group:-1003989022466:**8** (5 chars)
```
Where the number before `(5 chars)` is the topic/thread ID.

This means the watcher cannot reliably determine which topic a message arrived in by just parsing the `inbound message` line. Solution: correlate the timestamp between `Flushing text batch` (has topic_id) and `inbound message` (has message text).

### Inbound message timeline (debugging hints)

From the session:
```
11:55:37 — Flushing text batch agent:main:telegram:group:-1003989022466:8 → msg='你会做什么' (topic 8, Linxuan)
11:55:45 — response ready: ... time=8.2s
11:55:52 — Flushing text batch agent:main:telegram:group:-1003989022466:8 → msg='你好'
11:56:00 — response ready: ... time=8.1s
```

### Pitfalls from this session

1. **`find` the actual log path** — don't trust config.yaml paths. The actual gateway log may be in a different location.
2. **Multiple gateway processes may handle group messages** — even if one gateway is dedicated to supergroup, the MAIN gateway may also process supergroup messages (due to `allowed_chats` config). Check both logs.
3. **Bot re-add after token reset** — if you regenerate a bot token via BotFather, the bot is REMOVED from all groups. Must manually re-add as admin with "Access Messages" checkbox. `getMe` will show `can_read_all_group_messages: True` even if the bot isn't actually in the group anymore.

