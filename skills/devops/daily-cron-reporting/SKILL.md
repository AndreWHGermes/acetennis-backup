---
name: daily-cron-reporting
title: Daily Cron Reporting
description: Generate daily operational reports and weekly audit reports for cron jobs — collect cost data, health metrics, session context, create learning tasks, check Golden Library, and deliver via Telegram.
tags: [cron, report, daily, weekly, audit, health, costs, telegram, markdown, learning-tasks]
---

# Daily Cron Reporting

Generate a compact daily report from a cron job. No user present — deliver complete output in one message.

## Trigger

- `[IMPORTANT: You are running as a scheduled cron job]` — always run this skill
- User asks: "составь ежедневный отчёт", "daily report", "сформируй отчёт"
- Cron job mentions **weekly audit**, **system audit**, **еженедельный аудит** — route to the "Weekly audit report" section

## Steps

### 0. Load the right skill

If the cron job description mentions **weekly audit**, **system audit**, or **multi-agent audit** — first run the audit script, then follow section "Weekly audit report" below instead of the daily steps.

### 1. Run the data script

Try these paths in order:
```bash
bash ~/.hermes/scripts/daily-report.sh              # expected path
bash /opt/data/home/.hermes/scripts/daily-report.sh  # real path on acetennis server (home symlink)
bash /opt/data/scripts/daily-report.sh               # alt location
```

The script outputs three sections:
- **Cost data** (Markdown) — costs by task + model + totals + chart (may say "No cost data available yet")
- **`---HEALTH---`** (JSON) — `vault`, `ram_available_mb`, `disk_usage_pct`, `load_1m`
- **`---JSON_FOR_DASHBOARD---`** (ignore)

### 1b. Fallback: Query state.db directly

The `daily-report.sh` script may be a stub with "No cost data available yet". Real cost data exists in the Hermes `state.db` sessions table. Query it directly when the script returns nothing. See `references/cost-query-patterns.md` for ready-to-use aggregation queries.

Key observations from the schema:
- **`estimated_cost_usd`** — only populated for paid-tier models (deepseek-v4-pro); deepseek-v4-flash shows **$0.0000**
- **`started_at`** — REAL (Unix timestamp), use `date(started_at, 'unixepoch')` for SQLite date filtering
- **`source`** — `cron`, `telegram`, `subagent` — use for grouping by work channel
- **`title`** — nullable, contains session description for context

### 2. Get exchange rate

```bash
curl -s "https://www.cbr-xml-daily.ru/daily_json.js" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['Valute']['USD']['Value'])"
```

Fallback: `⸺` if unavailable.

### 3. Get disk details

```bash
df -h / | awk 'NR==2 {print $4, $2, $5}'
```

### 3b. Check ports and Docker

The `---HEALTH---` JSON from the script does NOT report port status or Docker health. Check separately:

```bash
# Check listening ports via /proc/net/tcp (works even without ss/netstat)
python3 -c "
import os
with open('/proc/net/tcp') as f:
    lines = f.read().strip().split('\n')[1:]
ports = set()
for l in lines:
    parts = l.strip().split()
    if len(parts) >= 2:
        port_hex = parts[1].split(':')[1]
        state = parts[3]
        if state == '0A':  # LISTEN
            ports.add(int(port_hex, 16))
print('Listening:', sorted(ports))
"

# Check Docker daemon
docker ps 2>&1 | head -3
# "Cannot connect to the Docker daemon" means daemon is down
```

### 4. Search sessions from yesterday

Call `session_search()` with yesterday's date or relevant topics to find what was worked on. If no sessions found from yesterday, note it transparently.

**Alternative**: Query `state.db` directly with the **topic-grouping pattern** in `references/cost-query-patterns.md` — this gives you a categorized view by project theme (tennis CMS, system maintenance, communication) with token counts and tool calls per topic. More reliable than `session_search()` for cron contexts where FTS5 may not find short titles.

### 5. Compose report

Use the **exact template** below. No extra text, no signature, no "вот отчёт" or "с уважением".

## Weekly audit report (extended cron pattern)

Use when a cron job asks you to run a weekly system audit script (e.g. `weekly-audit.py`). Different from daily reporting — involves diagnostics and follow-up actions, not just data collection.

### Workflow

**1. Run the audit script**
```bash
/opt/hermes/.venv/bin/python3 /opt/data/tools/weekly-audit.py
```
Look for these key sections in the output:
- **Лучшие цепочки** — top-performing pipelines with ratings
- **Проблемные агенты (деградация)** — agents with degrading quality scores
- **База знаний / уроки** — lesson count in `lessons.json`
- **Golden Reference Library** — which directories have records and which are empty
- **Рекомендации** — suggested Learning Tasks and Golden Library gaps

The report is also saved to `/opt/data/reports/audit_YYYY-MM-DD.md`.

**2. Deliver report via Telegram**
```bash
source /opt/data/.env
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -d "chat_id=<user_id>" \
  -d "text=<formatted_report>" \
  -d "parse_mode=Markdown"
```
- MTProto sessions (Telethon/Pyrogram) may be stale — the session file has an auth key but `get_me()` returns None and `is_user_authorized()` is False. **Always fall back to Bot API** via curl + `.env` sourced token.
- The `.env` file contains `TELEGRAM_BOT_TOKEN` — source it with `source /opt/data/.env` first.
- Find the target chat_id in `TELEGRAM_ALLOWED_USER_IDS` or `TELEGRAM_HOME_CHANNEL` env vars.

**3. Create Learning Tasks for degraded agents**

For each problematic agent from the audit, create a Learning Task:
```python
import importlib.util, sys
spec = importlib.util.spec_from_file_location('lt', '/opt/data/tools/learning-task.py')
lt = importlib.util.module_from_spec(spec)
sys.modules['lt'] = lt
spec.loader.exec_module(lt)
lt.create('agent-id', 'Причина снижения качества', 'Действие по обучению', 'weekly-audit')
```
- Tasks are stored in `/opt/data/state/learning_tasks.json`
- List tasks: `lt.list_tasks()`
- **Known issue**: Running `python3 tools/learning-task.py create ...` via terminal() may produce no stdout output and silently fail. Use the importlib approach above instead.

**4. Check Golden Library and suggest Scout**

From the audit report, identify which Golden Library directories are empty:
- `/opt/data/golden-library/architectures/`
- `/opt/data/golden-library/texts/`
- `/opt/data/golden-library/cases/`
- `/opt/data/golden-library/analytics/`
- `/opt/data/golden-library/premium-home-references/`
- `/opt/data/golden-library/ux/`

If 3+ directories are empty, suggest Scout start populating them. Check if Scout has a cron job or if one needs to be created.

### Pitfalls

| Pitfall | Workaround |
|---------|------------|
| **MTProto session stale** | Don't attempt to re-auth — use Bot API (`curl + .env`). MTProto requires user interaction for auth. |
| **learning-task.py CLI produces no output** | Use importlib approach (see Step 3 above). The `__main__` guard works but terminal() doesn't capture its stdout reliably. |
| **Report too long for Telegram** | Split into multiple messages or truncate to essential data. Telegram has ~4096 char limit. |
| **Scout doesn't exist as cron yet** | Note the gap in your report; don't try to create the cron job without user direction. |
| **No sessions on a given day** | The state.db only records days with agent activity. If a day has zero sessions, report transparently — don't fabricate data from adjacent days. Check all profile DBs (`/opt/data/profiles/*/state.db`) before concluding no activity. |
| **state.db not accessible via sqlite3 CLI** | Use Python's `sqlite3` module — it's in stdlib and always available. The `sqlite3` binary may not be installed on minimal systems. |
| **Docker daemon not running** | `docker ps` returns "Cannot connect to the Docker daemon". Report as health issue — may need `systemctl start docker` or manual restart. Do not attempt to restart automatically without user direction. |
| **ss/netstat not installed** | Use `/proc/net/tcp` with Python instead: read hex port from column 2, check state `0A` (LISTEN). See port-checking snippet in Step 3b.

## Report Template (exact)

```
📋 **ОТЧЁТ — ДД Месяц**  
Курс: $1 = XX₽

═══
⚡️ **РАБОТА ЗА ДЕНЬ**

🔴 Тема — X₽ (Y%)
_что делали — 1 строка курсивом_
N вызовов · XM токенов · Модели

🔵 Тема — X₽ (Y%)
_что делали — 1 строка курсивом_
N вызовов · XM токенов · Модели

═══
💊 **ЗДОРОВЬЕ**
✅ Vault · ✅ Порты
⚠️ RAM: свободно XMB (Y%)
⚠️ Диск: свободно XGB из YGB

═══
📊 **ИТОГО:** N вызовов · XM токенов · X₽ ($Y)
V4 Pro: X% · V4 Flash: Y% · Кэш: Z%

💡 **ПРОБЛЕМЫ** (если есть — коротко словами)
• Проблема — что происходит и как исправили/планируем
```

### Formatting Rules

| Rule | Detail |
|------|--------|
| Format | Telegram Markdown: `**жирный**`, `_курсив_`, `` `моноширинный` `` |
| Dividers | `═══` (three equals signs) |
| Statuses | ✅ норма, ⚠️ внимание, ❌ проблема |
| Cost emoji | 🔴 >40%, 🟡 10-40%, 🔵 1-10%, ⚪ <1% |
| Per topic | Exactly ONE italic line per task — what was done |
| Numbers | 141.1M, 3 600 (разряды через пробел) |
| No problems | Omit the ПРОБЛЕМЫ section entirely |
| Delivery | ONE message, self-contained, no extra commentary |
| Silent | If nothing to report → respond with exactly `[SILENT]` |

## Handling Edge Cases

- **Script not found**: Try these paths in order:
  1. `~/.hermes/scripts/daily-report.sh` — expected default
  2. `/opt/data/home/.hermes/scripts/daily-report.sh` — acetennis server home symlink
  3. `/opt/data/scripts/daily-report.sh` — alt workspace location
  Report which failed. Fall back to direct `state.db` queries (see references/cost-query-patterns.md).
- **No cost data**: Say "Нет данных о затратах" in the work section. Still deliver health metrics.
- **No sessions from yesterday**: Note "сессии не зафиксированы, статистика не накоплена".
- **Script exits with error**: Still extract whatever health JSON was produced; report errors in ПРОБЛЕМЫ.

## Pitfalls

- **Do NOT use send_message or try to deliver output yourself.** The cron system delivers your final response automatically.
- **Do NOT add a signature**, greeting, or explanation of what you're doing.
- **Always run the actual script** — don't synthesize fake cost data if the script produces nothing. Report honestly.
- **The script path may differ** from what the user expected. Check `~/.hermes/scripts/` first, then `/opt/data/scripts/`.
- **Session search may be empty** on first runs. Don't force context — just report that there's no history.
