# Cron Job ID Mapping

Known cron job ID prefixes, their gateways, and what they do.

This table helps when `session_search` fails to find a session — you can grep `agent.log` by ID prefix to recover outcomes.

| ID Prefix | Cron Job | Gateway | session_search? | Typical Outcome |
|-----------|----------|---------|-----------------|-----------------|
| `11bbede06d12` | andre-stair-watchdog | main (default) | ✅ YES | 423+ checks/day, all `completed successfully` |
| `c8ccaca21c0e` | Ежедневный отчёт за день | main (default) | ✅ YES | `completed successfully` at ~04:17 MSK |
| `4c88b5c5d6d2` | Ежедневное обновление Wiki Yonote | gateway-office | ❌ NO | `completed successfully` at ~23:08 MSK |
| `4df896fc9c39` | Ежедневная уборка сервера | gateway-office | ❌ NO | `completed successfully` at ~04:02 MSK |
| `1fd*` | Мониторинг супергруппы | supergroup | ❌ NO | (check agent.log) |

## Recovery When session_search Misses

```bash
# Find completion status for a gateway-office cron job:
grep "2026-06-16.*\(4df\|4c8\)" /opt/data/logs/agent.log | grep "completed\|error\|failed"

# Find all cron jobs that ran on a given date:
grep "2026-06-16.*Running job" /opt/data/logs/agent.log | grep -oP "job '\K[^']+" | sort | uniq -c
```

## Session DB Paths

| Gateway | Session Store |
|---------|--------------|
| main (default) | `session_search` internal DB |
| gateway-office | `/opt/data/gateway-office/sessions/sessions.json` |
| supergroup | `/opt/data/profiles/supergroup/sessions/` |
