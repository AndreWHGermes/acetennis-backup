---
name: innovation-watch
description: Monitor external Telegram channels/bots for AI/automation innovations using the user's personal account via Telethon. Collect messages into a feed file, analyze via Scout agent, and maintain a findings registry for Business Machine roadmap input.
---

# Innovation Watch

Monitor external Telegram sources (channels, bots) for innovations in AI, neural networks, automation, and nocode — feed findings into Business Machine development roadmap.

## Trigger conditions
- User says "следи за этим каналом", "добавь в мониторинг", "отслеживай новинки"
- User shares a Telegram link (@channel or https://t.me/...) and asks to monitor it
- User asks "что нового", "какие новинки", "проведи исследование" from monitored sources

## Architecture

```
@mrAndrez (Telethon) → innovation_collector.py (cron every 3h) → innovation-feed.md → Scout (cron 2×/day) → innovation-watch.md → report to user
```

## Setup Steps

### 1. Subscribe via Telethon
Use the user's main account session (`/opt/data/main_account.session`) with api_id=29627607.

For channels: use `JoinChannelRequest` then `get_messages`.
For bots: use `send_message('/start')` then `get_messages`.

```python
from telethon.tl.functions.channels import JoinChannelRequest
await client(JoinChannelRequest(channel='@channel_name'))
entity = await client.get_entity('@channel_name')
messages = await client.get_messages(entity, limit=10)
```

### 2. Create the collector script
Script at `~/.hermes/scripts/innovation_collector.py` (symlinked from `/opt/data/scripts/innovation_collector.py`).

Uses `/opt/data/venv_research/bin/python3` (Telethon installed there).
Outputs to `/opt/data/innovation-feed.md`.

### 3. Create the no_agent cron job
- `deliver=local`, `no_agent=true`
- Schedule: `0 */3 * * *` (every 3 hours)
- Script: `innovation_collector.py`

### 4. Update the Scout cron job
Scout reads `/opt/data/innovation-feed.md`, finds useful items, writes to `/opt/data/innovation-watch.md`, reports to user.

### 5. Maintain the findings registry
`/opt/data/innovation-watch.md` — structured as:
```markdown
# 🆕 Innovation Watch — реестр находок
## Источники (table)
## Находки (by date)
```

## Files
- `/opt/data/scripts/innovation_collector.py` — collector script (all sources)
- `/opt/data/innovation-feed.md` — raw feed (auto-generated every 3h)
- `/opt/data/innovation-watch.md` — curated findings registry
- `/opt/data/office-design/innovation-plan.md` — development plan derived from findings

## Adding a new source

1. Add to `SOURCES` list in `innovation_collector.py`:
   ```python
   ('@new_channel', 'Description'),
   ```
2. Subscribe via Telethon (step 1 above)
3. Update `innovation-watch.md` sources table
4. The Scout cron picks it up automatically

## Pitfalls

- **Bots vs Channels**: Bots (`@xxx_bot`) need `/start` before reading messages. Channels need `JoinChannelRequest`. Web t.me preview only shows "START BOT" for bots — useless without auth.
- **Telethon venv**: Telethon is NOT in the default Python. Always use `/opt/data/venv_research/bin/python3`.
- **Script location for cron**: `no_agent` cron scripts must be in `~/.hermes/scripts/`. Use symlinks from `/opt/data/scripts/`.
- **Browser vs Telethon**: Browser-based t.me snapshots show almost nothing without auth. Always prefer Telethon with the user's real account for full content access.
