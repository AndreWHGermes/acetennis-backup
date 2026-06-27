---
name: daily-cron-reporting
title: Daily Cron Reporting
description: Generate daily operational reports for cron jobs — collect cost data, health metrics, session context, and compose a compact Telegram-formatted report.
tags: [cron, report, daily, health, costs, telegram, markdown]
---

# Daily Cron Reporting

Generate a compact daily report from a cron job. No user present — deliver complete output in one message.

## Trigger

- `[IMPORTANT: You are running as a scheduled cron job]` — always run this skill
- User asks: "составь ежедневный отчёт", "daily report", "сформируй отчёт"

## Steps

### 1. Run the data script

```bash
bash ~/.hermes/scripts/daily-report.sh
```

The script outputs three sections:
- **Cost data** (Markdown) — costs by task + model + totals + chart (may say "No cost data available yet")
- **`---HEALTH---`** (JSON) — `vault`, `ram_available_mb`, `disk_usage_pct`, `load_1m`
- **`---JSON_FOR_DASHBOARD---`** (ignore)

### 2. Get exchange rate

```bash
curl -s "https://www.cbr-xml-daily.ru/daily_json.js" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['Valute']['USD']['Value'])"
```

Fallback: `⸺` if unavailable.

### 3. Get disk details

```bash
df -h / | awk 'NR==2 {print $3, $2, $5}'
```

### 4. Search sessions from yesterday

Call `session_search()` with yesterday's date or relevant topics to find what was worked on. If no sessions found from yesterday, note it transparently.

### 5. Compose report

Use the **exact template** below. No extra text, no signature, no "вот отчёт" or "с уважением".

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

- **Script not found**: Try both `/opt/data/scripts/daily-report.sh` and `~/.hermes/scripts/daily-report.sh`. Report which failed.
- **No cost data**: Say "Нет данных о затратах" in the work section. Still deliver health metrics.
- **No sessions from yesterday**: Note "сессии не зафиксированы, статистика не накоплена".
- **Script exits with error**: Still extract whatever health JSON was produced; report errors in ПРОБЛЕМЫ.

## Pitfalls

- **Do NOT use send_message or try to deliver output yourself.** The cron system delivers your final response automatically.
- **Do NOT add a signature**, greeting, or explanation of what you're doing.
- **Always run the actual script** — don't synthesize fake cost data if the script produces nothing. Report honestly.
- **The script path may differ** from what the user expected. Check `~/.hermes/scripts/` first, then `/opt/data/scripts/`.
- **Session search may be empty** on first runs. Don't force context — just report that there's no history.
