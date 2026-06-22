# UX/UI Report Template — User-Approved 2026-06-21

Final compact format for the daily Telegram report. ONE message, stands out from regular chat with emoji markers and Telegram Markdown.

## Template

```
📋 **ОТЧЁТ — ДД Месяц**
Курс: $1 = XX₽

⚡️ **РАБОТА ЗА ДЕНЬ**

🔴 Тема — X₽ (Y%)
_что делали — 1 строка курсивом_
N вызовов · XM токенов · Модели

🔵 Тема — X₽ (Y%)
_что делали — 1 строка курсивом_
N вызовов · XM токенов · Модели

💊 **ЗДОРОВЬЕ**
✅ Vault · ✅ DeepSeek
⚠️ RAM: свободно XMB (Y%)
⚠️ Диск: свободно XGB из YGB

📊 **ИТОГО:** N вызовов · XM токенов · X₽ ($Y)
V4 Pro: X% · V4 Flash: Y% · Кэш: Z%

💡 **ПРОБЛЕМЫ** (если есть — удалить секцию если нет)
• Проблема — что происходит и как исправили
```

## Formatting Rules

- **Telegram Markdown only:** `**жирный**`, `_курсив_`, `\`моноширинный\``
- **Status emoji:** ✅ normal, ⚠️ attention, ❌ broken
- **Cost emoji per topic:** 🔴 >40%, 🟡 10-40%, 🔵 1-10%, ⚪ <1%
- **Numbers:** `141.1M` format, spaces for thousands: `3 600`
- **One italic commentary line per topic** — what was actually accomplished
- **Models on same line:** `V4 Pro/V4 Flash` (comma-separated, no ×N counts)
- **If no problems** → omit 💡 section entirely
- **NO sign-offs:** never "с уважением", "вот отчёт", "всего хорошего"
- **Health data** comes from `---HEALTH---` JSON in script output: vault, ram_free_mb, ram_pct, disk_used, disk_total

## What Changed from Old Format

| Old | New |
|-----|-----|
| Multiple verbose sections | 4 compact sections |
| Unicode bar charts `████░░` | Removed (dashboard only) |
| No health status | 💊 ЗДОРОВЬЕ section |
| No problem narrative | 💡 ПРОБЛЕМЫ — what & how fixed |
| 4-5 paragraphs per topic | 1 italic line + 1 stats line |
| Model table | Inline in ИТОГО line |
