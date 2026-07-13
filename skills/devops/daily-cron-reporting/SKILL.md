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

### 1c. Last resort: Parse agent.log directly

**When BOTH `state.db` AND `session_search()` fail** (e.g. database disk image is malformed, FTS5 broken), parse `/opt/data/logs/agent.log` directly. The log records every API call with provider, model, token counts (in/out/cache), and session ID. This is your ultimate fallback — the log never has a corrupt DB problem.

See `references/agent-log-parsing.md` for ready-to-use grep/awk patterns: session categorization, token aggregation by model, cost estimation, and cron job name discovery.

Key patterns from agent.log:
- `API call` lines contain `model=`, `in=`, `out=`, `cache=`, `latency=`
- Session IDs: cron jobs → `cron_<hex>_<datestamp>`, user sessions → `<datestamp>_<hex>`
- `Running job '...' (ID: <hex>)` reveals human-readable cron job names
- `Turn ended` lines give `api_calls=N`, `tool_turns=N`, `response_len=N` per turn

Key observations from the schema:
- **`estimated_cost_usd`** — only populated for paid-tier models (deepseek-v4-pro); deepseek-v4-flash shows **$0.0000**
- **`started_at`** — REAL (Unix timestamp), use `date(started_at, 'unixepoch')` for SQLite date filtering
- **`source`** — `cron`, `telegram`, `subagent` — use for grouping by work channel
- **`title`** — nullable, contains session description for context

### 2. Get exchange rate

```bash
curl -s "https://www.cbr-xml-daily.ru/daily_json.js" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['Valute']['USD']['Value'])"
```

Fallback (when cbr-xml-daily.ru is unreachable):
```bash
curl -s "https://open.er-api.com/v6/latest/USD" | python3 -c "import sys,json; d=json.load(sys.stdin); r=d.get('rates',{}).get('RUB','?'); print(r)"
```

If both fail: `⸺` if unavailable.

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

Call `session_search()` with the ISO date string (`2026-07-03` format) — cron session titles contain the date in `Jul 03` format which FTS5 indexes well. Search also by relevant topics if date search returns few results.

**Primary: Query state.db directly with the topic-grouping classifier**
The most complete picture comes from `references/cost-query-patterns.md` — the `classify()` function that handles BOTH named sessions AND untitled subagent sessions (via time-window proximity). This yields a categorized view by project theme with token counts, API calls, and model mix. Use this as PRIMARY; `session_search()` and `.usage.json` are secondary context.

**Fallback: Skill usage data as activity signal**
When `session_search()` returns little or nothing, read `/opt/data/skills/.usage.json` — it contains `last_used_at` timestamps per skill. Filter for entries where `last_used_at` falls within yesterday's range. This provides a reliable secondary signal of what was worked on, especially for user-created skills patched during the day (cms-dev-rules, custom-visual-editor, design-quality-protocol, etc.).

```python
# Quick check in Python
import json
from datetime import datetime, timezone, timedelta

with open('/opt/data/skills/.usage.json') as f:
    usage = json.load(f)

now = datetime.now(timezone.utc)
yesterday_end = now.replace(hour=0, minute=0, second=0, microsecond=0)
yesterday_start = yesterday_end - timedelta(days=1)

for skill, data in usage.items():
    last = data.get('last_used_at')
    if last:
        ts = datetime.fromisoformat(last)
        if yesterday_start <= ts < yesterday_end:
            print(f"{skill}: use={data['use_count']}, patches={data['patch_count']} @ {last}")
```

**Alternative**: Query `state.db` directly with the **topic-grouping pattern** in `references/cost-query-patterns.md` — this gives you a categorized view by project theme (tennis CMS, system maintenance, communication) with token counts and tool calls per topic. More reliable than `session_search()` for cron contexts where FTS5 may not find short titles.

### 5. Compose report

Use the **exact template** below. No extra text, no signature, no "вот отчёт" or "с уважением".

### Cost estimation when no data exists

If both `daily-report.sh` AND `state.db` produce zero cost data (common: deepseek-v4-flash has `estimated_cost_usd=$0`), estimate from session counts:

- Count sessions found via `session_search()` or `.usage.json` yesterday
- Estimate ~1 500–2 500 input tokens + ~500–1 000 output tokens per session for cron work, 3 000–8 000 each for user-interactive sessions
- DeepSeek V4 Flash: ~$0.15/M input, ~$0.60/M output tokens
- DeepSeek V4 Pro: ~$2/M input, ~$8/M output tokens
- 1 USD ≈ 88 RUB (check cbr-xml-daily.ru for current rate)

Use the **activity breakdown** (skills with most patches/uses = most expensive work) to distribute costs. Label estimates with `(оценка)` in the report. If truly zero data → report "Нет данных о затратах" and deliver only health + activity summary.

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

**3. Create Learning Tasks for degraded agents**\n\nFor each problematic agent from the audit, create a Learning Task:\n```python\nimport importlib.util, sys\nspec = importlib.util.spec_from_file_location('lt', '/opt/data/tools/learning-task.py')\nlt = importlib.util.module_from_spec(spec)\nsys.modules['lt'] = lt\nspec.loader.exec_module(lt)\nlt.create('agent-id', 'Причина снижения качества', 'Действие по обучению', 'weekly-audit')\n```\n- Tasks are stored in `/opt/data/state/learning_tasks.json`\n- List tasks: `lt.list_tasks()`\n- **Known issue**: Running `python3 tools/learning-task.py create ...` via terminal() may produce no stdout output and silently fail. Use the importlib approach above instead.\n\n**⚠️ Critical: Check existing LTs before creating new ones.**\nRead `/opt/data/state/learning_tasks.json` first. If tasks for the same agents already exist with `status: "open"`, do NOT create duplicates. Instead:\n- Report that LTs already exist and are still open\n- Suggest closing stale LTs if the quality issue has been resolved, or escalating if it hasn't\n- The previous audit (e.g. 29.06) may have already created LTs that are still pending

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
| **MTProto session stale** | Don't attempt to re-auth — use Bot API via Python `requests.post` reading `.env` directly. MTProto requires user interaction. The shell-based `source /opt/data/.env` + `curl` approach has token masking issues (Hermes masks tokens in terminal output). Better: write a small Python script that opens `.env`, extracts `TELEGRAM_BOT_TOKEN=...` via string split, and calls `requests.post(url, json=payload)`. See `references/telegram-bot-delivery.md` for a ready-to-use template. |
| **Bot token masked in terminal output** | Hermes security layer masks `875164...zRAg` in both `grep` and Python print. Don't rely on echoing the token — just use it programmatically. The actual value is the full 46-char token (`bot_id:AAH...hash`). |
| **`TELEGRAM_BOT_TOKEN` line may be masked in .env** | Even `.env` shows `875164...zRAg` on terminal grep. Python `open('/opt/data/.env').read()` reads the real token. Use that in scripts; ignore what terminal echoes. |
| **Bot API user for delivery** | Andrey's chat_id: `399924132`. Bot: `@GermesMCP_bot` (id: `8751647587`). |
| **learning-task.py CLI produces no output** | Use importlib approach (see Step 3 above). The `__main__` guard works but terminal() doesn't capture its stdout reliably. Also check `/opt/data/state/learning_tasks.json` directly to confirm. |
| **Existing LTs not checked before creating new ones** | Always read `learning_tasks.json` first. If open LTs exist for the same agents, don't create duplicates — report them as still pending. |
| **Bot token masked in terminal** | Don't rely on echoing the token for debugging — use Python's `open().read()` which gets the real value. See `references/telegram-bot-delivery.md`. |
| **Report too long for Telegram** | Split into multiple messages or truncate to essential data. Telegram has ~4096 char limit. |
| **Scout doesn't exist as cron yet** | Note the gap in your report; don't try to create the cron job without user direction. |
| **No sessions on a given day** | The state.db only records days with agent activity. If a day has zero sessions, report transparently — don't fabricate data from adjacent days. Check all profile DBs (`/opt/data/profiles/*/state.db`) before concluding no activity. |
| **state.db not accessible via sqlite3 CLI** | Use Python's `sqlite3` module — it's in stdlib and always available. The `sqlite3` binary may not be installed on minimal systems. |
| **Docker daemon not running** | `docker ps` returns "Cannot connect to the Docker daemon". Report as health issue — may need `systemctl start docker` or manual restart. Do not attempt to restart automatically without user direction. |
| **ss/netstat not installed** | Use `/proc/net/tcp` with Python instead: read hex port from column 2, check state `0A` (LISTEN). See port-checking snippet in Step 3b. |
| **state.db shows $0 cost for all models** | deepseek-v4-flash sessions have real token counts but `estimated_cost_usd` = $0. Only v4-pro gets cost populated. Use manual estimation (see "Cost estimation when no data exists") or add a ПРОБЛЕМЫ entry noting cost tracking is not configured. |
| **Session search returns only cron sessions, misses user sessions** | Cron sessions have date in title (`Jul 03`). User sessions often have generic titles. Also search by `.usage.json` `last_used_at` field (see Step 4) and query state.db directly by timestamp range. |
| **"Script not found" error shows wrong path** | The cron job error says `/opt/data/scripts/daily-report.sh` not found, but the script lives at `~/.hermes/scripts/daily-report.sh`. The `~/.hermes/` path resolves to `~/.hermes/` even when the cron job's CWD is different. Always try `~/.hermes/scripts/daily-report.sh` FIRST despite the error path. |
| **daily-report.sh returns stub data but HEALTH JSON is valid** | Even when the script outputs "No cost data available yet", it still produces valid `---HEALTH---` JSON. Parse that before falling back to state.db queries — don't discard the entire script output. |

## Report Template (exact)

User specifies format per-session. Default template below. When the user provides a custom template with explicit divider positions (`═══`), headers, or section ordering — use THAT, not the default.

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

📊 **ИТОГО:** N вызовов · XM токенов · X₽ ($Y)
V4 Pro: X% · V4 Flash: Y% · Кэш: Z%

═══

💡 **ПРОБЛЕМЫ** (если есть — коротко словами)
• Проблема — что происходит и как исправили/планируем
```

### Formatting Rules

| Rule | Detail |
|------|--------|
| Format | Telegram Markdown: `**жирный**`, `_курсив_`, `` `моноширинный` `` |
| Dividers | `═══` (three equals signs) — separate top header, work section, health section, and problems section |
| Statuses | ✅ норма, ⚠️ внимание, ❌ проблема |
| Cost emoji | 🔴 >40%, 🟡 10-40%, 🔵 1-10%, ⚪ <1% |
| Per topic | Exactly ONE italic line per task — what was done |
| \"N вызовов\" | Use `api_call_count` (LLM API requests), NOT `tool_call_count` (function calls) |
| Numbers | 141.1M, 3 600 (разряды через пробел) |
| No problems | Omit the ПРОБЛЕМЫ section entirely |
| Delivery | ONE message, self-contained, no extra commentary |
| Silent | If nothing to report → respond with exactly `[SILENT]` |

## Handling Edge Cases

- **Script not found**: Try these paths in order:
  1. `~/.hermes/scripts/daily-report.sh` — expected default
  2. `/opt/data/home/.hermes/scripts/daily-report.sh` — acetennis server home symlink
  3. `/opt/data/scripts/daily-report.sh` — alt workspace location
  Report which failed. Fall back to direct `state.db` queries (see references/cost-query-patterns.md) and skill `.usage.json` analysis (see Step 4).
- **Script is a stub (hardcoded "No cost data available yet")**: This is expected — the daily-report.sh is a skeleton that only collects system health (`---HEALTH---` JSON). It does NOT produce real cost data. Always follow up with state.db queries + skill usage analysis + manual cost estimation.
- **state.db corrupt AND session_search() fails** ("database disk image is malformed"): Fall back to agent.log parsing (see Step 1c + `references/agent-log-parsing.md`). This is the ultimate fallback — the log file is append-only and always readable. Use grep/awk to extract every API call, categorize by session prefix (cron_ vs user), and reconstruct the full picture of yesterday's activity.
- **No cost data from any source**: Say "Нет данных о затратах" in the work section. Still deliver health metrics and activity summary.
- **No sessions from yesterday**: Note "сессии не зафиксированы, статистика не накоплена".
- **Script exits with error**: Still extract whatever health JSON was produced; report errors in ПРОБЛЕМЫ.

## Pitfalls

- **Do NOT use send_message or try to deliver output yourself.** The cron system delivers your final response automatically.
- **Do NOT add a signature**, greeting, or explanation of what you're doing.
- **Always run the actual script** — don't synthesize fake cost data if the script produces nothing. Report honestly.
- **The script path may differ** from what the user expected. Check `~/.hermes/scripts/` first, then `/opt/data/scripts/`.
- **Session search may be empty** on first runs. Don't force context — just report that there's no history.
