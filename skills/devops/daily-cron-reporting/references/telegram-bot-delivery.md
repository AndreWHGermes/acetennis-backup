# Telegram Bot API delivery — working template

## When to use

MTProto session (Telethon/Pyrogram) is stale — `is_user_authorized()` returns False even though `.session` file exists. Fall back to Bot API.

## Working pattern (Python + requests)

```python
import requests

# Read token from .env directly (reads real value despite terminal masking)
with open('/opt/data/.env') as f:
    for line in f:
        line = line.strip()
        if line.startswith('TELEGRAM_BOT_TOKEN=***            token = line.split('=', 1)[1]
            break

# @GermesMCP_bot — id: 8751647587
TARGET_USER = 399924132  # Андрей

url = f"https://api.telegram.org/bot{token}/sendMessage"
resp = requests.post(url, json={
    "chat_id": TARGET_USER,
    "text": "**Report content here**",
    "parse_mode": "Markdown"
}, timeout=15)
```

## Key details

| Field | Value |
|-------|-------|
| Bot username | `@GermesMCP_bot` |
| Bot ID | `8751647587` |
| Target user (Андрей) | `399924132` |
| API base | `https://api.telegram.org/bot{token}/sendMessage` |
| Token source | `/opt/data/.env` → `TELEGRAM_BOT_TOKEN=` |
| Parse mode | `Markdown` |
| Token format | `1234567890:AAH...hash` (~46 chars) |
| Token masking | Hermes masks output (`***`), but file reads return real value |

## Fallback when requests not available

```bash
# WRONG: source + curl — token echoed in console gets masked, hard to debug
# BETTER: Python script with open().read()
```

## References in this repo

- `/opt/data/tools/send-audit-bot.py` — full working example (audit report delivery)
- `/opt/data/tools/send-audit-recs.py` — recommendations delivery example
- `/opt/data/scripts/hitl_send.py` — HITL with inline keyboard buttons
