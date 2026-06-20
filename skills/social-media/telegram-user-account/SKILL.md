---
name: telegram-user-account
description: Operate a Telegram user account via Telethon — send voice messages, monitor incoming DMs and mentions, set up automated watchers with per-sender escalation rules. Covers session setup, voice note sending, private-message monitoring via cron, and the cron+script+agent pipeline for reacting to new private messages.
---

# Telegram User Account (Telethon)

Operate a Telegram user account alongside your Hermes bot. User accounts have more capabilities than bots: sending voice notes, reading group messages without being admin, initiating calls, managing BotFather, and more.

## Capabilities vs Bot

| Capability | Bot | User Account (Telethon) |
|---|---|---|
| Send text messages | ✅ | ✅ |
| Send voice notes | ✅ (via file upload) | ✅ (native `voice_note=True`) |
| Receive messages | ✅ (via gateway/webhook) | ✅ (via iter_messages) |
| Read group history | ❌ (needs admin) | ✅ (always) |
| Initiate calls | ❌ | ✅ (via MTProto raw calls) |
| Manage BotFather | ❌ | ✅ |
| Create groups/topics | ⚠️ (limited) | ✅ |
| Generate invite links | ❌ | ✅ |
| Monitor incoming DMs | ✅ (gateway) | ✅ (via watcher script) |

## Setup

```python
from telethon import TelegramClient

api_id = 27665061  # from my.telegram.org
api_hash = "d342d81185ca4402c848418aa13ea12b"
session_path = "/opt/data/telegram_user_andrey"  # .session file auto-created

client = TelegramClient(session_path, api_id, api_hash)
await client.connect()

if not await client.is_user_authorized():
    # First time: need phone number + code
    await client.send_code_request("+7 995 623-82-86")
    code = input("Enter code from Telegram: ")
    await client.sign_in("+7 995 623-82-86", code)

me = await client.get_me()
print(f"Authorized as: {me.first_name} (@{me.username})")
```

### Session Persistence

The `.session` file is created on first successful auth. Subsequent runs don't need the phone/code — just connect:

```python
client = TelegramClient("/opt/data/telegram_user_andrey", api_id, api_hash)
await client.connect()
if not await client.is_user_authorized():
    # Session expired — re-auth needed
    pass
```

Session files live at: `/opt/data/telegram_user_andrey.session` (the `.session` extension is added automatically by Telethon).

### Telethon Session Path Caveat

When creating a TelegramClient, pass the path WITHOUT the `.session` extension. Telethon appends it automatically:
```python
# CORRECT:
client = TelegramClient("/opt/data/telegram_user_andrey", api_id, api_hash)

# WRONG — will create a second session file:
client = TelegramClient("/opt/data/telegram_user_andrey.session", api_id, api_hash)
```

The resulting file will be `/opt/data/telegram_user_andrey.session`.

## Sending Voice Messages

```python
from telethon.tl.types import PeerUser

voice_file = "/tmp/voice_note.oga"  # OGG/Opus format

# Generate voice via Piper TTS:
import subprocess
subprocess.run([
    "/opt/hermes/.venv/bin/piper",
    "--model", "/opt/data/cache/piper-voices/ru_RU-irina-medium.onnx",
    "--output_file", voice_file
], input="Привет!".encode(), timeout=30)

# Send as voice note:
result = await client.send_file(
    PeerUser(432117799),   # recipient Telegram ID
    voice_file,
    voice_note=True,
)
print(f"Sent! Message ID: {result.id}")
```

**Piper model paths:**
- Model: `/opt/data/cache/piper-voices/ru_RU-irina-medium.onnx`
- Config: `/opt/data/cache/piper-voices/ru_RU-irina-medium.onnx.json`
- Alternative: `/opt/data/piper-data/ru_RU-irina-medium.onnx`

**Piper binary:** `/opt/hermes/.venv/bin/piper` (from Hermes venv)

## Finding Users

### By Username

```python
from telethon import functions

result = await client(functions.contacts.ResolveUsernameRequest(
    username="fedorkap"
))
user = result.users[0]
print(f"ID: {user.id}, Name: {user.first_name} {user.last_name or ''}")
```

### By Search

```python
result = await client(functions.contacts.SearchRequest(
    q="Фёдор",
    limit=10
))
for u in result.users:
    print(f"{u.first_name} ({u.id}) @{u.username or 'no'}")
```

### List Recent Dialogs

```python
async for dialog in client.iter_dialogs(limit=30):
    entity_id = dialog.entity.id
    name = dialog.name or "Unknown"
    print(f"[{entity_id}] {name}")
```

## Finding Users: API ID vs Telegram ID

There are TWO different IDs:

- **API ID** (from my.telegram.org) — `27665061` — used for app authorization
- **Telegram User ID** — numeric ID of a user in Telegram (e.g., Fedor = `432117799`)

The API ID identifies YOUR application. The Telegram User ID identifies a specific user you want to message. **They are different numbers.**

```python
# CORRECT:
API_ID = 27665061        # your app's API ID from my.telegram.org
FEDOR_ID = 432117799     # Fedor's Telegram user ID

client = TelegramClient(session, API_ID, API_HASH)
await client.send_message(PeerUser(FEDOR_ID), "Hi!")
```

## Watcher: Monitor Incoming Messages (Two Patterns)

Monitor the user account for new private messages or mentions. Two approaches, trade off latency vs simplicity.

### Pattern A — Cron Polling (simpler, 5-min delay)

Use a cron job running every 5 minutes. Good for low-traffic accounts.

```
Cron (every 5m)
  ├─ script -> andre_watcher.sh -> andre_watcher.py
  │     └─ iter_dialogs -> iter_messages for each dialog
  │           └─ filters: private chats + mentions only
  │           └─ compares against last known msg_id (state file)
  │           └─ outputs JSON array of new messages
  │
  └─ prompt (agent)
        └─ reads script output from context
        └─ for each message:
              ├─ Fedor (ID 432117799) → reply via Telethon + report
              └─ Other → notify user ("📩 В @AndreStair написал [имя]: [текст]")
        └─ if no messages: [SILENT] (suppress delivery)
```

### Pattern B — Real-Time Listener (instant, preferred)

Use Telethon's event system (`@client.on(events.NewMessage)`) with a persistent daemon. Messages arrive immediately — no polling delay.

**Architecture:**

```
Telethon (permanent connection)
    ↓ event (instant)
andre_listener.py (HTTP health :8770)
    ↓ JSON events via pipe
andre_reactor.py
    ├→ Фёдор (ID 432117799) → generate Piper TTS → send voice reply → notify Andrey
    └→ Others → notify Andrey ("📩 В @AndreStair написал [имя]: [текст]")
```

**The listener (`andre_listener.py`)** — keeps a permanent Telethon connection:
```python
import asyncio, json, logging
from telethon import TelegramClient, events
from telethon.tl.types import Message

SESSION_PATH = "/opt/data/telegram_user_andrey"
API_ID = 27665061
API_HASH = "d342d81185ca4402c848418aa13ea12b"

async def run_listener():
    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.connect()
    
    if not await client.is_user_authorized():
        log.error("NOT_AUTHORIZED")
        return
    
    @client.on(events.NewMessage)
    async def handler(event):
        msg = event.message
        if not isinstance(msg, Message) or msg.out:
            return  # skip own messages
        
        sender = await msg.get_sender()
        if not hasattr(sender, 'first_name'):
            return  # skip groups/channels (private only)
        
        event_data = {
            "type": "private",
            "sender_name": f"{sender.first_name or ''} {sender.last_name or ''}".strip(),
            "sender_username": f"@{sender.username}" if hasattr(sender, 'username') and sender.username else "",
            "sender_id": sender.id,
            "text": (msg.text or "")[:500],
        }
        # Output JSON line to stdout (piped to reactor)
        print(json.dumps(event_data, ensure_ascii=False), flush=True)
    
    # Optional: HTTP health endpoint
    from http.server import HTTPServer, BaseHTTPRequestHandler
    # ... serves status at 127.0.0.1:8770
    
    await client.run_until_disconnected()
```

**The reactor (`andre_reactor.py`)** — reads JSON lines from stdin, applies spam filter → access rules → action:

```python
# Spam check runs FIRST, before any access-rule evaluation
if is_spam(text, sender_id, sender_username):
    print(f"🚫 SPAM blocked", flush=True)
    return  # silently drop

user_info = FULL_ACCESS_USERS.get(sender_id)
if user_info:
    # Generate voice reply → send → notify Andrey
    ...
else:
    # Whitelist-only mode: silently ignore
    print(f"🔇 Ignored (not in whitelist): {sender_name}", flush=True)
```
async def main():
    while True:
        line = sys.stdin.readline()
        if not line:
            await asyncio.sleep(0.5)
            continue
        try:
            await handle_event(json.loads(line.strip()))
        except json.JSONDecodeError:
            continue

asyncio.run(main())
```

**Running the pipeline:**
```bash
cd /opt/data
exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_listener.py 2>&1 \
| exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_reactor.py 2>&1
```

Use `terminal(background=true)` to start. Include a health check after a few seconds.

**Start script** (`/opt/data/scripts/start-andre-listener.sh`):
```bash
#!/bin/bash
PID_FILE="/tmp/andre_stair_listener.pid"
if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
    echo "Already running"; exit 0
fi

nohup bash -c '
cd /opt/data
exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_listener.py 2>&1 \
| exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_reactor.py 2>&1
' > /tmp/andre_stair_listener.log 2>&1 &

echo $! > "$PID_FILE"
echo "Started PID $! | Health: http://127.0.0.1:8770 | Log: /tmp/andre_stair_listener.log"
```

**Health endpoint:** `http://127.0.0.1:8770` returns JSON with `status` and `latest_events`.

### Pattern A — Cron Polling (simpler, 5-min delay) [original approach below]



### State File

Watcher state lives at `/opt/data/andre_stair_watcher_state.json` (auto-created):

```json
{
  "432117799": 1622,      // dialog_id → last processed message_id
  "-1001141864847": 810347
}
```

The state file is read at start, updated after each run. This prevents re-processing old messages.

### Python Watcher Script

```python
import asyncio, os, json
from telethon import TelegramClient

SESSION_PATH = "/opt/data/telegram_user_andrey"
API_ID = 27665061
API_HASH = "d342d81185ca4402c848418aa13ea12b"
STATE_FILE = "/opt/data/andre_stair_watcher_state.json"

FEDOR_ID = 432117799  # full access

async def main():
    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.connect()
    if not await client.is_user_authorized():
        print(json.dumps({"error": "NOT_AUTHORIZED"}))
        return
    
    me = await client.get_me()
    
    state = {}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            state = json.load(f)
    
    new_messages = []
    
    async for dialog in client.iter_dialogs(limit=30):
        entity = dialog.entity
        dialog_id_str = str(dialog.id)
        last_known = state.get(dialog_id_str, 0)
        
        if entity.id == me.id:
            continue
        
        is_private = hasattr(entity, 'first_name')
        
        async for msg in client.iter_messages(entity, limit=5, min_id=last_known):
            if msg.out:
                continue
            if not isinstance(msg, Message):
                continue
            if msg.id <= last_known:
                continue
            
            # Get sender
            sender = await msg.get_sender() if msg.sender_id else None
            sender_name = "Unknown"
            if sender:
                if hasattr(sender, 'first_name'):
                    sender_name = f"{sender.first_name or ''} {sender.last_name or ''}".strip()
                elif hasattr(sender, 'title'):
                    sender_name = sender.title
                else:
                    sender_name = str(sender.id)
            
            # For groups: only report mentions
            msg_text = msg.text or ""
            mentioned = False
            if me.username and f"@{me.username}" in msg_text.lower():
                mentioned = True
            
            if not (is_private or mentioned):
                continue
            
            new_messages.append({
                "type": "private" if is_private else "group_mention",
                "dialog_name": dialog.name or "Unknown",
                "dialog_id": dialog.id,
                "sender_name": sender_name,
                "sender_id": sender_id,
                "text": msg_text[:300],
                "msg_id": msg.id,
                "date": str(msg.date),
            })
            
            if msg.id > last_known:
                last_known = msg.id
        
        if last_known > 0:
            state[dialog_id_str] = last_known
    
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)
    
    print(json.dumps(new_messages, ensure_ascii=False, indent=2))

asyncio.run(main())
```

### Shell Wrapper Script

Paths:
- Canonical: `/opt/data/skills/social-media/telegram-user-account/scripts/andre_watcher.sh` (skill copy)
- Runtime: `/opt/data/scripts/andre_watcher.sh` (active copy)
- Cron symlink: `~/.hermes/scripts/andre_watcher.sh` → runtime copy

```bash
#!/bin/bash
OUTPUT=$(/opt/data/venv_research/bin/python3 /opt/data/scripts/andre_watcher.py 2>&1)

# Validate JSON
echo "$OUTPUT" | python3 -c "import sys,json; json.load(sys.stdin); exit(0)" 2>/dev/null || {
    echo "WATCHER_ERROR: $OUTPUT"
    exit 1
}

# Format for cron context
python3 -c "
import json, sys
data = json.load(sys.stdin)
if not data:
    exit(0)
for msg in data:
    sender = f\"{msg['sender_name']} \".strip()
    print(f\"NEW|{msg['dialog_name']}|{sender}|{msg['text'][:200]}\")
" <<< "$OUTPUT"
```

### Cron Job Creation

```python
cronjob(
    action="create",
    schedule="every 5m",
    name="Наблюдатель @AndreStair",
    script="andre_watcher.sh",
    prompt="""Ты — наблюдатель user-аккаунта @AndreStair.

Запусти скрипт: bash ~/.hermes/scripts/andre_watcher.sh и проверь его вывод.

Алгоритм:
1. Если скрипт ничего не вывел (пусто) — ответь ровно "[SILENT]" и ничего больше.
2. Если ошибка — напиши пользователю: "ошибка watcher @AndreStair: [текст]"
3. Если сообщения в формате NEW|диалог|отправитель|текст:
   а) Фёдор (ID 432117799) — ответь ему через Telethon, представься, спроси чем помочь
   б) Любой другой — напиши пользователю: "📩 В @AndreStair написал [имя]: [текст]"

Важно: Если сообщений нет — ТОЛЬКО [SILENT]. Не отправляй пустых сообщений.""",
    deliver="origin"
)
```

## Per-Sender Access Rules

| Sender ID | Sender Name | Action |
|---|---|---|
| 432117799 | @fedorkap (Фёдор) | Полный доступ — ответить, помочь, работать |
| 655646373 | @DrLubov_Vishnyakova (Любовь) | Полный доступ — ответить голосом, помочь |
| Любой другой | — | **Молча игнорировать** (whitelist-only mode). НЕ уведомлять Андрея. |

Rules are encoded in the reactor: `FULL_ACCESS_USERS` dict for full-access users. Everyone else → `print("🔇 Ignored")`, no notification to Andrey.

### Spam Filtering (Reactor v1.1)

The reactor includes a `is_spam()` check that runs BEFORE access-rule evaluation:

```python
import re

SPAM_PATTERNS = [
    r'\bUSDT\b', r'\bUSDC\b', r'\bBTC\b', r'\bETH\b',   # crypto spam
    r't\.me/\S+',                                          # t.me invites
    r'加群', r'兼职', r'二拾', r'20块', r'一个20',       # Chinese spam
    r'免费查档', r'免费看片', r'免费搜索',                  # bot spam
    r'купил.?usdt', r'продам.?usdt',                       # USDT buy/sell
]

def has_chinese(text):
    return bool(re.search(r'[\u4e00-\u9fff]', text))

def is_spam(text, sender_id, sender_username):
    if not text:
        return False
    # Chinese-heavy messages
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff\uff00-\uffef\u3000-\u303f]', text))
    if chinese_chars > 3 or (chinese_chars > 0 and len(text) < 30):
        return True
    # Known spam patterns
    text_lower = text.lower()
    for pat in SPAM_PATTERNS:
        if re.search(pat, text_lower):
            return True
    # Auto-generated usernames with suspicious content
    if sender_username and re.match(r'^[a-z]{4,}\d+$', sender_username) and len(text) < 20:
        return True
    return False
```

Spam is silently dropped: `print("🚫 SPAM blocked")` then `return`. No notification to Andrey, no reply, no memory write.

## Pitfalls

- **`.session` extension is auto-added** by Telethon. Pass the path without it.
- **Session may expire** — if `is_user_authorized()` returns False, re-auth needed.
- **iter_messages min_id** — use the state file value as `min_id` to skip already-processed messages. Start with `min_id=0` (last_known default) on first run.
- **Watcher filters: skip own messages** — check `msg.out` property.
- **Skip Telegram service** — entity.id == 777000 is Telegram notifications, ignore.
- **Don't re-process** — save last_known msg_id to state file after each run.
- **Group spam is normal** — the user account may receive spam DMs from bots (Chinese crypto spam, t.me invites, etc.). The reactor's `is_spam()` filter catches these before they reach Andrey. Whitelist-only mode ensures only FULL_ACCESS_USERS generate notifications.
- **Shell script path rule** — cron's `script` parameter must be a bare filename in `~/.hermes/scripts/`. Symlink from project dir: `ln -sf /opt/data/scripts/andre_watcher.sh ~/.hermes/scripts/andre_watcher.sh`
- **Bash heredoc trap** — use `python3 << 'PYEOF'` with single-quoted delimiter to prevent bash from interpreting Python f-strings containing `{:slicing}`.
- **Voice file format** — Telegram accepts OGG/Opus (`.oga` or `.ogg`). Piper outputs raw WAV if you don't specify format; add `--output_file /tmp/x.oga` and it auto-converts. Silero outputs WAV → convert with ffmpeg.
- **No parallel runs** — watcher creates state file at end. If two cron ticks overlap, the second one might read stale state. Use `lockfile` or keep tick interval > script runtime (5 min is safe).
- **Creating groups and invite links** — `CreateChatRequest` needs at least one other user entity. Result is `InvitedUsers.updates` (iterable of updates). Extract `chat_id` from `UpdateChatParticipants.participants.chat_id`. For `ExportChatInviteRequest`, use **negative** chat_id (`-5489016410`). See `references/creating-groups-and-invites.md`.
- **Channel feed collection** — subscribe to channels/bots, collect messages into a feed file, delegate analysis to Scout agent. See `references/channel-feed-collection.md`.
