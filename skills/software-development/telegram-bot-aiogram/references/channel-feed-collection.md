# Channel Subscription + Feed Collection Pattern

## Use case

Monitor multiple Telegram channels/chats for useful content. Collect their messages into a feed file, then delegate analysis to a Scout agent.

## Architecture

```
Cron (every 3h, no_agent)
  ├─ innovation_collector.py (Telethon)
  │     ├─ Subscribe to channels: @chat_neuro, @incubeai_pro
  │     ├─ Read latest 10 messages from each
  │     └─ Write → /opt/data/innovation-feed.md
  │
Cron (twice daily, with Scout agent)
  ├─ Read innovation-feed.md
  ├─ Find useful insights for Business Machine
  ├─ Record → /opt/data/innovation-watch.md
  └─ Report → Telegram (if findings)
```

## Collector Script

```python
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from pathlib import Path

SOURCES = [
    ('@chat_neuro', 'Chat name'),
    ('@incubeai_pro', 'Channel name'),
    ('@kbaranova_bot', 'Bot name'),
]

async def main():
    client = TelegramClient(SESSION, API_ID, API_HASH)
    await client.connect()
    
    lines = ['# Feed\n']
    for username, title in SOURCES:
        entity = await client.get_entity(username)
        messages = await client.get_messages(entity, limit=10)
        lines.append(f'## {title}\n')
        for m in messages:
            if m.text:
                lines.append(f'### {m.date}\n\n{m.text[:500]}\n---\n')
    
    OUTPUT.write_text(''.join(lines))
    await client.disconnect()
```

## Key gotchas

- **Bots** show only "START" on web preview but give full message history via Telethon once subscribed
- **Subscribe** with `JoinChannelRequest` for channels, or `client.send_message(bot, '/start')` for bots
- **Use main account** (`@mrAndrez`) not bot accounts — bots can't read channel history
- **Feed file path**: `/opt/data/innovation-feed.md` — collocated with watch file for Scout
- **Cron delivery**: collector uses `no_agent=true, deliver=local` (script writes file silently)
- **Scout reads file** not browser — after subscription, Telethon is the sole data source

## Scout Delegation

The Scout cron job reads the feed file and delegates to a subagent:
```python
delegate_task(
    goal="Analyze innovation-feed.md for Business Machine insights",
    context="Read /opt/data/innovation-feed.md, find useful AI/automation ideas...",
    toolsets=["terminal", "file", "web"]
)
```
