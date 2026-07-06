# UX Audit Methodology (Browser-based)

## When to run
After Builder completes implementation. Before reporting to user. Independent from design-token Critic check.

## Setup
```python
from hermes_tools import browser_navigate, browser_vision, browser_click, browser_snapshot
```

## Page-by-page checklist (for each tab/page)

### Visual check
1. `browser_navigate(url)` — open the page
2. `browser_vision(annotate=true)` — full visual screenshot with annotations
3. Check: blocks not overlapping, grid alignment, text not truncated
4. Check: empty states show meaningful messages (not just blank/Spinner forever)

### Interactive check
5. `browser_snapshot` — list all interactive elements
6. `browser_click` on buttons, filters, dropdowns
7. Verify: buttons respond, dropdowns open/close, filters apply

### Responsive check
8. `browser_console(expression="document.body.scrollWidth")` — check for horizontal overflow
9. Check: layout doesn't break at mobile widths

## Scaling for many pages (10+)
Split into parallel waves of 5-6 pages each. Each wave = one delegate_task subagent.

Wave targets:
- Wave 1: Sales, Stocks, Funnel, Ads, Bidder
- Wave 2: Repricer, P&L, ABC/XYZ, KPIs, Watermarks
- Wave 3: PIM, My Stock, Integrations, Task Runs, Admin Actions, System

## BormoStats tab paths (as reference)
| Page | Hash path |
|------|-----------|
| Dashboard | #/dashboard |
| Sales | #/sales |
| Stocks | #/stocks |
| Funnel | #/funnel |
| Ads | #/ads |
| Bidder | #/bidder |
| Repricer | #/repricer |
| P&L | #/pnl |
| ABC/XYZ | #/abcXyz |
| KPIs | #/kpis |
| Watermarks | #/watermarks |
| PIM | #/pim |
| My Stock | #/myStock |
| Integrations | #/integrations |
| Task Runs | #/taskRuns |
| Admin Actions | #/adminActions |
| System | #/system |
