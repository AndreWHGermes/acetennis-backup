# Agent.log parsing for report fallback

When `state.db` is corrupt and `session_search()` fails, reconstruct the daily report from `/opt/data/logs/agent.log`.

## One-liner pipeline: all API calls from yesterday

```bash
grep "2026-07-11" /opt/data/logs/agent.log | grep "API call"
```

(replace date with yesterday's ISO date)

## Total calls, model breakdown

```bash
# Total calls
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | wc -l

# By model
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep -oP 'model=\S+' | sort | uniq -c | sort -rn

# Total input/output tokens
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep -oP 'in=\d+' | cut -d= -f2 | awk '{s+=$1} END {print s}'
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep -oP 'out=\d+' | cut -d= -f2 | awk '{s+=$1} END {print s}'
```

## Session categorization: cron vs user

```bash
# Cron sessions — ID starts with "cron_"
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep "cron_" | wc -l

# User sessions — ID is datestamp_hex (no "cron_" prefix)
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep -v "cron_" | wc -l

# Tokens per group
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep "cron_" | grep -oP 'in=\d+' | cut -d= -f2 | awk '{s+=$1} END {print s}'
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep -v "cron_" | grep -oP 'in=\d+' | cut -d= -f2 | awk '{s+=$1} END {print s}'
```

## Cron job identification (human-readable names)

```bash
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "Running job" | grep -oP "Running job '[^']+'" | sort -u
```

Example output — maps hex IDs to human names:
- `cron_506ab794094c` → FitClub Server Watcher
- `cron_bb6f83871503` → 📜 Хранитель — ежедневный бэкап
- `cron_6a6d39ebf566` → 🔑 Мастер Ключей — ежедневная верификация
- `cron_4df896fc9c39` → Ежедневная уборка сервера
- `cron_7ca2e326653d` → marketplace-analyst-daily
- `cron_f7c46f896cc1` → memory-hygiene-check
- `cron_7d650dea9790` → 🔍 Скаут — ежедневный мониторинг
- `cron_4c88b5c5d6d2` → Ежедневное обновление Wiki Yonote
- `cron_c8ccaca21c0e` → Ежедневный отчёт за день

## Per-job breakdown

```bash
# Calls for a specific job
grep "cron_SESSIONID" /opt/data/logs/agent.log | grep "API call" | wc -l

# Tokens for a specific job
grep "cron_SESSIONID" /opt/data/logs/agent.log | grep "API call" | grep -oP 'in=\d+' | cut -d= -f2 | awk '{s+=$1} END {print s " input"}'
grep "cron_SESSIONID" /opt/data/logs/agent.log | grep "API call" | grep -oP 'out=\d+' | cut -d= -f2 | awk '{s+=$1} END {print s " output"}'
```

## Cost estimation (agent.log doesn't store costs)

Use manual estimates when state.db cost column shows $0 (common for deepseek-v4-flash):

| Model | Cached in ($/M) | Input ($/M) | Output ($/M) |
|-------|-----------------|------------|-------------|
| V4 Flash | ~0.07 | ~0.27 | ~1.10 |
| V4 Pro | ~0.14 | ~0.55 | ~2.19 |

```bash
# Estimate V4 Flash cost from tokens
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep "v4-flash" | grep -oP 'in=\d+' | cut -d= -f2 | awk '{s+=$1} END {printf "Input: %.2fM\n", s/1000000}'
grep "YYYY-MM-DD" /opt/data/logs/agent.log | grep "API call" | grep "v4-flash" | grep -oP 'out=\d+' | cut -d= -f2 | awk '{s+=$1} END {printf "Output: %.2fM\n", s/1000000}'
```

## Known limitations

- No cost data: agent.log only records token counts, not dollar costs. Estimate manually.
- No per-session titles: log records session IDs but not human-readable titles for user sessions.
- No cache hit rate per-call in aggregatable form: each call has `cache=X/Y (Z%)` — parse individually for accurate blended rate.
- File rotation: agent.log may be rotated. Check `ls -la /opt/data/logs/agent.log*` for archives.
