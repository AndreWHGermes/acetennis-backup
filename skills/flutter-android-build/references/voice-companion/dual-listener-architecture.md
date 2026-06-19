# Dual Telegram Listener — Two-Bot Architecture

Created during night session 06.06.2026. Runtime at `/opt/data/scripts/dual_listener.py`.

## Purpose

Hermes needs to listen to TWO Telegram bots simultaneously:
1. @hermvois_bot — voice commands from the app + incoming voice messages from the user
2. @GermesMCP_bot — text commands from the user (currently 404, waiting for new token)

**Cannot use a single getUpdates** because:
- Only ONE client can long-poll a bot at a time (HTTP 409 Conflict)
- The Android app already polls @hermvois_bot via its Isolate
- Hermes polls @GermesMCP_bot for user commands

## Architecture

```python
BotListener 1 (@hermvois_bot) → asyncio.Queue → Message Processor → Telegram notification
BotListener 2 (@GermesMCP_bot) → asyncio.Queue ↗
```

Each `BotListener`:
- Runs as an `asyncio` task (not a full thread)
- Has its own token, `last_update_id`, and exponential backoff
- Polls `getUpdates?timeout=25` with `allowed_updates=["message"]`
- Puts messages into a shared `asyncio.Queue`

## Telegram API Access Fix

Python `urllib.request.urlopen()` returns **HTTP 404** on this server for Telegram API calls. The fix is to use **`http.client.HTTPSConnection`** instead:

```python
# ❌ Will FAIL with 404:
urllib.request.urlopen('https://api.telegram.org/bot{token}/getMe')

# ✅ Works correctly:
import http.client
conn = http.client.HTTPSConnection('api.telegram.org', timeout=30)
conn.request('GET', f'/bot{token}/getMe')
response = conn.getresponse()
data = json.loads(response.read().decode())
conn.close()
```

Root cause: Python urllib may route through IPv6 on this server.

## Backoff Strategy

```python
backoff = 1  # initial
# On each error:
backoff = min(backoff * 2, 60)  # 1→2→4→8→16→32→60 max
# Reset on success:
backoff = 1
```

## Status

- ✅ @hermvois_bot: connected, listening (PID active)
- ⏳ @GermesMCP_bot: waits for valid token (current returns 404)
