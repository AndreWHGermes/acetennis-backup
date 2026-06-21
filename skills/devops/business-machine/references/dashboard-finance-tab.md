# Finance Dashboard Tab

Added 20.06.2026. See also: skill `cron-daily-report` → `references/finance-dashboard-integration.md`.

## Quick reference for adding a Finance tab to the dashboard:

1. **Add nav item** in sidebar:
   ```html
   <div class="nav-item" data-tab="tab-finance"><span class="nav-icon">💰</span> Финансы</div>
   ```

2. **Add tab content** div:
   ```html
   <div class="tab-content" id="tab-finance">
     <h1 class="page-title">💰 Финансы</h1>
     <p class="page-subtitle">Расходы на LLM по дням, моделям и задачам</p>
     <div id="finance-content"></div>
   </div>
   ```

3. **Add to TAB_NAMES** object (or breadcrumbs show wrong name):
   ```js
   var TAB_NAMES = {
     // ...
     'tab-finance': 'Финансы'
   };
   ```

4. **Add render call** to BOTH `switchTab()` and `refreshCurrentTab()`:
   ```js
   if (tabId === 'tab-finance') renderFinance();
   ```

5. **Add to mobile popup** for phone users:
   ```html
   <div class="mobile-popup-item" data-tab="tab-finance"><span class="nav-icon">💰</span> Финансы</div>
   ```

6. **Implement renderFinance()** — fetches `/office/finance.json` produced by `collect-finance.py`

## Common pitfalls when adding tabs

- **Forgetting TAB_NAMES** → breadcrumb shows wrong page name (usually stays on previous tab's name)
- **Forgetting switchTab render call** → tab opens but content is empty (blank page)
- **Forgetting refreshCurrentTab** → auto-refresh doesn't update the tab content
- **Forgetting mobile popup** → mobile users can't access the tab