# Dashboard Finance Tab — Implementation Pattern

Added 21.06.2026. Documents how to add a new data-driven tab to the Business Machine dashboard.

## Architecture

```
┌─ cron 04:15 ───────────────────────────────────────┐
│ daily-report.sh                                     │
│   → parses agent.log                                │
│   → fetches live USD→RUB rate (open.er-api.com)     │
│   → outputs markdown report + JSON block            │
│   → JSON delimiter: ---JSON_FOR_DASHBOARD---        │
└────────────────────────────────────────────────────┘
                         │
                         ▼
┌─ cron 04:30 (db5af26b5efa) ────────────────────────┐
│ collect-finance.sh → collect-finance.py             │
│   → calls daily-report.sh                           │
│   → extracts JSON block                             │
│   → appends to /opt/data/finance.json (90 days)     │
│   → computes model_totals                           │
│   → deploys to /var/www/dashboard/finance.json      │
│   → preserves original usd_to_rub per day           │
└────────────────────────────────────────────────────┘
                         │
                         ▼
┌─ Dashboard (browser) ───────────────────────────────┐
│ Finance tab fetches /office/finance.json             │
│   → 4 stat cards (today/month/total/days)           │
│   → model breakdown bars                            │
│   → daily bar chart (last 14 days)                  │
│   → detail table with per-day rows + task subtotals │
└────────────────────────────────────────────────────┘
```

## Adding a New Tab — Checklist

When adding a new tab to the dashboard:

1. **Sidebar nav item** — add `<div class="nav-item" data-tab="tab-XXX">` in the sidebar
2. **Mobile popup** — add `<div class="mobile-popup-item" data-tab="tab-XXX">` for mobile users
3. **Tab content div** — `<div class="tab-content" id="tab-XXX">` with render div inside
4. **switchTab()** — add `if (tabId === 'tab-XXX') renderXXX();` in switchTab()
5. **refreshCurrentTab()** — add same line in refreshCurrentTab()
6. **renderXXX()** function — builds HTML from D (data.json) or fetches external JSON
7. **TAB_NAMES** — add entry in the TAB_NAMES object (near top of JS)

## Pitfalls

- **Missing switchTab entry** — if renderXXX() is only added to refreshCurrentTab but NOT switchTab, the tab will be empty on first load (switchTab is the primary entry point). Always update BOTH.
- **Async data loading** — if renderXXX() does async fetch, the initial snapshot may show empty content. Use callback pattern or render a loading state first.
- **Collapse blocks** — use `onclick="toggleCollapse(this)"` for all new collapsible sections. The refactored function supports both single-arg (element) and two-arg (IDs) calling conventions.
- **Browser cache** — after deploying new HTML, verify with browser_navigate + cache-busting query param. Ask user to hard-refresh if tab shows empty.

## Files

| File | Purpose |
|------|---------|
| `/opt/data/scripts/daily-report.sh` | Parses agent.log, outputs markdown + JSON |
| `/opt/data/scripts/collect-finance.py` | Extracts JSON, accumulates finance.json, deploys |
| `/opt/data/scripts/collect-finance.sh` | Wrapper for cron |
| `~/.hermes/scripts/daily-report.sh` | Cron symlink |
| `~/.hermes/scripts/collect-finance.sh` | Cron symlink |
| `/opt/data/finance.json` | Accumulated daily finance data (local) |
| `/var/www/dashboard/finance.json` | Deployed copy for dashboard fetch |
| `/opt/data/dashboard-project/index.html` | Dashboard HTML with Finance tab |
