# Server Health & Maintenance Automation (June 2026)

Created during night session 06.06.2026 for Hermes server (91.132.57.16).

## Crontab Schedule

```cron
# ── Hermes automatic schedule ──
0 3 * * * bash /opt/data/scripts/health-check.sh > /dev/null 2>&1
0 4 * * * bash /opt/data/scripts/cleanup.sh > /dev/null 2>&1
0 */2 * * * ps aux | grep -q '[d]ual_listener' || python3 /opt/data/scripts/dual_listener.py > /opt/data/cron/output/dual_listener.log 2>&1 &
```

| Time | Action | Description |
|------|--------|-------------|
| 03:00 daily | `health-check.sh` | Sends diagnostic report to Telegram |
| 04:00 daily | `cleanup.sh` | Removes temp files, clears caches |
| Every 2h | Dual Listener check | Restarts if crashed |

## Health Check Script (`/opt/data/scripts/health-check.sh`)

Reports to Telegram (@hermvois_bot) with HTML formatting:
- CPU usage (%)
- RAM (used/total/available)
- Swap usage
- Disk usage
- Uptime
- Process health (Hermes gateway, Dual Listener, Yonote)
- Listening ports count
- Temp file sizes (/tmp, .cache)
- @hermvois_bot connectivity check

## Cleanup Script (`/opt/data/scripts/cleanup.sh`)

```
🧹 Cleanup tasks:
  • voice_*.ogg older than 1h → delete
  • cmd_*.wav older than 1h → delete
  • /tmp files older than 24h → delete
  • pip cache → purge
  • npm cache → clean force
  • logs older than 7 days → gzip
  • image_cache older than 48h → delete
```

## Token Management

**SECURE VAULT** at `/opt/data/secure-vault/README.md` — contains all tokens, passwords, API keys.

The dual_listener.py script reads the bot token dynamically from `config.dart` rather than hardcoding it.

## Telegram API Access Quirk

On this server, **Python `urllib.urlopen()` fails with 404** for Telegram API calls, while **`http.client` works** and **`curl` works**.

Root cause: likely IPv6 vs IPv4 routing. The fix in dual_listener.py:
```python
import http.client
conn = http.client.HTTPSConnection('api.telegram.org', timeout=30)
conn.request('GET', f'/bot{token}/getUpdates?...')
data = json.loads(conn.getresponse().read().decode())
conn.close()
```
