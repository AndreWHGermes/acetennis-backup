# Finance Dashboard Integration

Added 20.06.2026. The finance subsystem tracks LLM spending per day, model, and task.

## Components

| Component | Path | Schedule | Purpose |
|---|---|---|---|
| daily-report.sh v2.0 | /opt/data/scripts/daily-report.sh | Cron 04:15 | Parses agent.log, computes multi-model cost in USD→RUB |
| collect-finance.py | /opt/data/scripts/collect-finance.py | Cron 04:30 | Extracts JSON block, appends to finance.json |
| finance.json | /opt/data/finance.json | Updated daily | 90-day rolling window of daily cost data |
| Dashboard tab | /var/www/dashboard/index.html | Live | Finance tab with cards, chart, detail table |

## Data flow

```
agent.log (yesterday)
  → daily-report.sh (fetches live $→₽ rate)
    → markdown report (delivered to user)
    → ---JSON_FOR_DASHBOARD--- block
      → collect-finance.py
        → /opt/data/finance.json (append, preserve rate)
          → sshpass deploy → /var/www/dashboard/finance.json
            → Dashboard JS fetch → render tab
```

## Key design decisions

1. **Prices in USD, conversion to RUB at runtime.** DeepSeek bills in USD. The script fetches live rate from open.er-api.com. Rate is preserved per-day in finance.json so historical values stay consistent.

2. **Cache-aware pricing.** V4 Flash/Pro have aggressive cache discounts (50×-120× cheaper). The cost formula separates cache-hit tokens from fresh input.

3. **Per-day rate preservation.** When collect-finance.py updates an existing day, it preserves the original `usd_to_rub` rate and recalculates RUB values with it. This prevents rate drift when re-running old reports.

4. **JSON block pattern.** The script appends `---JSON_FOR_DASHBOARD---` followed by JSON. The collector finds and parses this block. This keeps the markdown report human-readable while providing machine-parseable data.

## Dashboard tab implementation

The Finance tab uses the standard collapse-section pattern with:
- 4 stat cards (last day, month, total, days tracked)
- Model breakdown bars (V4 Pro red, V4 Flash blue, V3 green)
- CSS bar chart (14-day window, height proportional to max)
- Detail table with per-day model × task breakdown
- Protocol block at bottom with green active indicator

### toggleCollapse fix (20.06.2026)

The `toggleCollapse` function was updated to accept both:
- `toggleCollapse(this)` — element-based (newer blocks)
- `toggleCollapse('bodyId', 'chevronId')` — ID-based (legacy blocks)

Implementation:
```js
function toggleCollapse(header) {
  if (arguments.length === 2) {
    var body = document.getElementById(arguments[0]);
    var chevron = document.getElementById(arguments[1]);
  } else {
    var body = header.nextElementSibling;
    var chevron = header.querySelector('.collapse-chevron');
  }
  if (body) body.classList.toggle('open');
  if (chevron) chevron.classList.toggle('open');
}
```

### UX audit findings (20.06.2026)

Bugs found and fixed during first UX audit:
1. `TAB_NAMES` missing `tab-finance` → breadcrumb showed wrong name
2. "Сегодня" card showed yesterday's data → changed to "Вчера (MM-DD)"
3. "За месяц" = 0 with 1 day → now sums all days in current month
4. No update timestamp → added "Обновлено: DD.MM.YYYY HH:MM МСК"
5. 12 sidebar items ungrouped → added nav-divider separators
