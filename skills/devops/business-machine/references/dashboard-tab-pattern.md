# Dashboard Tab Addition Pattern

How to add a new tab to the Business Machine dashboard (`/opt/data/dashboard-project/index.html`, deployed to `/var/www/dashboard/index.html`).

## 1. Data layer (dashboard-data.json)

Add the data field to `/opt/data/dashboard-data.json`. For example, adding `"products"`:

```json
"products": [
  {"id":"...","name":"...","type":"...","url":"...","date":"...","status":"active","desc":"...","agents":["Гермес"],"icon":"🏕️"}
]
```

**IMPORTANT:** After adding a new top-level field, update `collect-metrics.py` to preserve it. Add to the `# Static fields from base` block:
```python
"products": base.get("products", []),
```

## 2. HTML: Sidebar nav item

Add between existing nav items:
```html
<div class="nav-item" data-tab="tab-products"><span class="nav-icon">📦</span> Продукты</div>
```

## 3. HTML: Tab content

Add after an existing tab-content div:
```html
<div class="tab-content" id="tab-products">
  <h1 class="page-title">📦 Продукты</h1>
  <p class="page-subtitle">Продукты и сервисы Бизнес-Машины</p>
  <div id="products-content"></div>
</div>
```

## 4. Mobile navigation

Add to bottom-nav (5 main tabs) or mobile-popup (overflow items):
```html
<div class="mobile-popup-item" data-tab="tab-products"><span class="nav-icon">📦</span> Продукты</div>
```

## 5. JS: Render function

```javascript
function renderProducts() {
  var el = document.getElementById('products-content');
  if (!el) return;
  if (!D || !D.products) return;
  var html = '';
  for (var i = 0; i < D.products.length; i++) {
    var p = D.products[i];
    // Build card with icon, name, type badge, status, description, date, agents, link
    html += '<div class="project-item">';
    html += '<div class="project-header">';
    html += '<span style="font-size:24px">' + (p.icon || '📦') + '</span>';
    html += '<span class="project-name">' + p.name + '</span>';
    html += '<span class="badge">' + p.type + '</span>';
    html += '<span class="status-badge">' + p.status + '</span>';
    html += '</div>';
    html += '<div class="project-body">';
    html += '<p>' + p.desc + '</p>';
    html += '<span>📅 ' + p.date + '</span>';
    html += '<a href="' + p.url + '" target="_blank">🔗 Открыть →</a>';
    html += '</div>';
    html += '</div>';
  }
  el.innerHTML = html || '<div class="placeholder">Нет продуктов</div>';
}
```

## 6. JS: Wire up in BOTH switchTab AND refreshCurrentTab

**CRITICAL — two separate functions need updates:**

### A) switchTab() — called on tab click and page init
```javascript
if (tabId === 'tab-products') renderProducts();
```
This is the MAIN entry point. Without this, clicking the tab in the sidebar does NOTHING.

### B) refreshCurrentTab() — called on auto-refresh (60s interval)
```javascript
if (tabId === 'tab-products') renderProducts();
```
This keeps the tab content fresh during auto-refresh.

### C) TAB_NAMES — REQUIRED for breadcrumbs
```javascript
'tab-products': 'Продукты',
```
Without this entry, the breadcrumb bar shows the WRONG page name (keeps showing the previous tab's name). The `switchTab()` function reads `TAB_NAMES[tabId]` to update `#currentPageName`. Missing entry = stale breadcrumb. **This is not optional** — add it every time you add a tab.

### D) toggleCollapse compatibility
When adding collapsible blocks with `onclick="toggleCollapse(this)"`, ensure the JS function supports the single-argument form:
```javascript
function toggleCollapse(header) {
  if (arguments.length === 2) {
    // Old path: toggleCollapse('bodyId', 'chevronId')
    var body = document.getElementById(arguments[0]);
    var chevron = document.getElementById(arguments[1]);
  } else {
    // New path: toggleCollapse(this) — find body next to header
    var body = header.nextElementSibling;
    var chevron = header.querySelector('.collapse-chevron');
  }
  if (body) body.classList.toggle('open');
  if (chevron) chevron.classList.toggle('open');
}
```
The single-argument form avoids generating unique IDs for dynamically-rendered content.

## 7. Deploy

```bash
cat /opt/data/dashboard-project/index.html | sshpass -p '@ceTenn1s' ssh root@91.132.57.16 "cat > /var/www/dashboard/index.html"
```

## 8. Verify

```bash
# Check nav items count
grep -c 'nav-item.*data-tab' index.html

# Check tab renders
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 "curl -sI http://localhost:8085/office/ | head -3"

# Check data endpoint has the field
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 "python3 -c \"import json; d=json.load(open('/var/www/dashboard/data.json')); print('products' in d)\""
```

## Pitfalls

- **Collector overwrites new fields.** Always add new top-level keys to the preservation list in `collect-metrics.py`.
- **Browser caching.** After deploy, verify via curl on the host, not browser (browser may serve cached HTML/JSON).
- **JS syntax errors.** Extract inline JS with `sed` and run `node --check` before deploying. A single missing bracket kills ALL JS on the page.
- **🔴 `switchTab` vs `refreshCurrentTab` — DIFFERENT functions.** The tab's render function MUST be wired into BOTH. `switchTab()` fires on user click and page init; `refreshCurrentTab()` fires on 60s auto-refresh. Adding to only one results in: (a) tab empty when clicked (missing switchTab), or (b) tab stale after auto-refresh (missing refreshCurrentTab). This caused the Finance tab to appear blank on first deploy — renderFinance was only in refreshCurrentTab, not switchTab.
- **Collapsible sections: `open` class on `collapse-body`.** To start a section expanded, add class `open` to BOTH `collapse-chevron` and `collapse-body`. Without it, content is hidden until user clicks.
- **Mobile popup.** New tabs must be added to `mobile-popup` div for mobile users. Without this, tab is only accessible on desktop sidebar.
