---
name: web-dashboard-development
description: Build live-data dashboards — Python API backend + systemd + Caddy + mobile-first HTML/CSS/JS with Chart.js, collapsible sections, and info modals.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [dashboard, web, caddy, api, systemd, chartjs, mobile-first, design]
    related_skills: [subagent-driven-development, claude-design, popular-web-designs]
---

# Web Dashboard Development

Create, redesign, or extend live-data web dashboards with a Python API backend, systemd service, Caddy reverse proxy, and mobile-first frontend.

## Architecture Pattern

```
User → Caddy (:8085) → /kanban → /var/www/dashboard/ (on host, copied via SCP from container)
                   
Data: Static JSON file (data.json + index.html) with agent, project, finance, server info.
Updated by: Hermes agent rewrites data.json on the container → SCP to host → Caddy serves updated files.

Note: Dashboard files were cleaned up during disk maintenance. Rebuild from scratch:
1. Create files in /opt/data/dashboard/ (container)
2. SCP to host: scp -i ~/.ssh/id_ed25519 /opt/data/dashboard/* root@172.17.0.1:/var/www/dashboard/
3. Caddy auto-serves at http://91.132.57.16:8085/kanban/

The old Python API (dashboard_api.py + systemd service) was not rebuilt — the static JSON approach 
is simpler and sufficient for the team dashboard + agent status use case.
```

## Multi-Role Team Workflow

For dashboard redesigns, use the multi-role orchestration pattern:

1. **Business Analyst** — audits current dashboard, creates requirements.md (user stories, gap analysis, priorities)
2. **Designer** — creates HTML prototype (new theme, layout, animations, charts)
3. **Programmer** — implements production-ready index.html combining both outputs

See `subagent-driven-development` skill → `references/multi-role-team-orchestration.md` for the orchestration pattern.

## Marketplace Analytics Dashboard Pattern

For dashboards that track sales across multiple marketplace accounts (Ozon, Wildberries, etc.), use this FastAPI backend + Chart.js frontend pattern.

### Backend Structure (FastAPI + SQLite)

```python
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
import sqlite3
from datetime import datetime, timedelta

app = FastAPI(title="Marketplace Analytics")

# SQLite schema for marketplace data:
# - sales: date, marketplace, orders, revenue, commissions, profit, products_sold
# - products: sku, name, marketplace, price, stock, orders_30d, revenue_30d, rating
# - recommendations: category, title, description, impact (high/medium/low), status

# ─── API endpoints ──────────────────────────────────────

@app.get("/api/overview")
def overview():
    """Главные KPI: выручка, заказы, средний чек, прибыль — 
    с разбивкой per_marketplace (ozon, wildberries)
    и периодами (today, week, month)"""
    return {
        "today": {"total": {...}, "per_marketplace": {"ozon": {...}, "wildberries": {...}}},
        "week": {...},
        "month": {...}
    }

@app.get("/api/sales/daily")
def daily_sales(days: int = 30):
    """Продажи по дням: [{date, ozon_orders, ozon_revenue, wb_orders, wb_revenue, total_revenue}]"""
    pass

@app.get("/api/products/top")
def top_products(limit: int = 10):
    """ТОП товаров по выручке с информацией: sku, name, marketplace, price, stock, rating"""
    pass

@app.get("/api/products/low-stock")
def low_stock(threshold: int = 10):
    """Товары с низким остатком — для алертов"""
    pass

@app.get("/api/recommendations")
def recommendations(status: str = "new"):
    """Рекомендации AI-ассистента: что улучшить"""
    pass

@app.get("/api/alerts")
def alerts():
    """Сводка алертов: низкие остатки + критические рекомендации"""
    pass

# Serve frontend static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
```

### Multi-Account Data Model (SQLite)

```sql
-- Каждая запись = день × площадка
CREATE TABLE sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    marketplace TEXT NOT NULL CHECK(marketplace IN ('ozon','wildberries','yandex_market')),
    orders INTEGER DEFAULT 0,
    revenue REAL DEFAULT 0.0,
    commissions REAL DEFAULT 0.0,
    profit REAL DEFAULT 0.0,
    products_sold INTEGER DEFAULT 0
);

-- Товары с привязкой к площадке
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT NOT NULL,
    name TEXT NOT NULL,
    marketplace TEXT NOT NULL,
    price REAL DEFAULT 0.0,
    stock INTEGER DEFAULT 0,
    orders_30d INTEGER DEFAULT 0,
    revenue_30d REAL DEFAULT 0.0,
    rating REAL DEFAULT 0.0
);

-- Рекомендации с категоризацией
CREATE TABLE recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,       -- pricing, stock, cards, rating
    title TEXT NOT NULL,
    description TEXT,
    impact TEXT CHECK(impact IN ('high','medium','low')),
    status TEXT DEFAULT 'new'
);
```

**Ключевые принципы:**
1. **`per_marketplace`** — данные по каждой площадке возвращаются отдельным ключом в JSON
2. **Итоги (total)** — агрегируются из per_marketplace на сервере, не на клиенте
3. **SQLite** — достаточно для MVP; для продакшена — PostgreSQL

### Frontend: Chart.js Dual-Dataset Pattern

```javascript
// График продаж по дням — две линии (Ozon + WB)
const ctx = document.getElementById('salesChart').getContext('2d');
new Chart(ctx, {
  type: 'line',
  data: {
    labels: dailyData.map(d => d.date.slice(5)),  // "06-25"
    datasets: [
      {
        label: 'Ozon',
        data: dailyData.map(d => d.ozon_revenue),
        borderColor: '#3182CE',
        backgroundColor: 'rgba(49,130,206,0.1)',
        fill: true,
        tension: 0.3
      },
      {
        label: 'Wildberries',
        data: dailyData.map(d => d.wb_revenue),
        borderColor: '#48BB78',
        backgroundColor: 'rgba(72,187,120,0.1)',
        fill: true,
        tension: 0.3
      }
    ]
  },
  options: {
    scales: { y: { beginAtZero: true, ticks: { callback: v => (v/1000).toFixed(0) + 'K' } } }
  }
});

// Круговая диаграмма — доля выручки по площадкам
new Chart(ctx2, {
  type: 'doughnut',
  data: {
    labels: ['Ozon', 'Wildberries'],
    datasets: [{ data: [ozonTotal, wbTotal], backgroundColor: ['#3182CE', '#48BB78'] }]
  }
});
```

### Multi-Account Display (UI Pattern)

Для отображения нескольких аккаунтов (напр. 2 Ozon + 2 WB) в KPI-карточках:

```javascript
// API возвращает per_marketplace с названием аккаунта
// "ozon_1", "ozon_2", "wildberries_1", "wildberries_2"
// Фронтенд группирует по площадке

const perMarketplace = data.month.per_marketplace;
const ozonTotal = Object.keys(perMarketplace)
  .filter(k => k.startsWith('ozon'))
  .reduce((s, k) => s + perMarketplace[k].revenue, 0);
const wbTotal = Object.keys(perMarketplace)
  .filter(k => k.startsWith('wildberries'))
  .reduce((s, k) => s + perMarketplace[k].revenue, 0);
```

### User Design Preferences (this environment)

- **Theme**: LIGHT only — soft gray background (#F5F7FA), white cards, no dark/black themes
- **Accent**: Soft blue (#3182CE) + teal (#4FD1C5), never purple/violet
- **Fonts**: Minimum 16px base, menu items 15-16px, headings 22-24px, compact on mobile
- **Card sizes**: Uniform — all same height via CSS grid `> * { height: 100% }`
- **Collapsible sections**: Every content section starts collapsed (▶), opens on click (▼). Except first/main section. Animated with max-height transition.
- **Info modals**: Click on any metric card → modal with Russian-language explanation ("Что это такое и зачем нужно"). Close by ✕, click-outside, or Escape.
- **Mobile navigation: THIS USER PREFERS SIDEBAR (left menu)** — not tab bar. When user said "всё мелко, свалили в кучу" about an earlier sidebar version, the fix was NOT to switch to bottom tab bar but to:
  1. Make sidebar items larger and fewer per page (group into categories)
  2. Use sidebar with logical section headers (Мониторинг / Бизнес / Админ)
  3. Each sidebar item leads to a dedicated page with all related indicators visible
  4. On mobile: burger menu → slides in from left with overlay
- **Sidebar grouping (this user)**: 3 groups with section headers:
  ```
  📊 МОНИТОРИНГ — Главная, Графики, Сервер, Docker
  💼 БИЗНЕС     — Агенты, Конвейер, Проекты
  ⚙️ АДМИН      — Cron, Финансы, Активность, Система
  ```
  Total 11 items. Each group has a visible label. Active item highlighted with blue left border.
- **Dashboard completeness principle**: Show ALL available indicators on dedicated pages. Do NOT subset or hide indicators in collapsibles. Previous version had more indicators and was described as "более наглядно" (more visual). Every page should display the full set of related metrics.
- **Bottom-sheet modals on mobile**: Modal slides up from bottom (`align-items: flex-end`), centered on desktop (`align-items: center`).
- **Auto-refresh**: Every 5 minutes via setInterval. Cache-busting with `fetch('data.json?'+Date.now())`.
- **Status indicator**: 🔄 timestamp badge (e.g. "🔄 только что", "🔄 5 мин назад") in header.

## Guide: Sidebar vs Tab Bar

Based on explicit user feedback, THIS user has a clear preference order:

1. **Sidebar (preferred)** — Left-side menu with section groups. User literally said: "мне нравится меню с левой стороны по различным вкладкам" (I like the menu on the left side with various tabs).
2. **Tab bar** — Only use if sidebar has been explicitly rejected after trying the sidebar-with-groups approach.

### Decision flow

```
User feedback: "всё мелко, свалили в кучу"
  │
  ├─ Was it a sidebar design? → Don't switch to tab bar!
  │   Fix: Add section groups, make items larger, 
  │   ensure each page has ALL indicators (completeness)
  │
  └─ Was it a single-page collapsible? → Try sidebar first
      with groups before tab bar
```

## Technical Implementation

### 1. Python API Backend

**Location on host:** `/opt/scripts/dashboard_api.py`
**Systemd service:** `dashboard-api.service`
**Systemd unit:** `/etc/systemd/system/dashboard-api.service`

```python
# Key patterns:
# - Base HTTP server (http.server)
# - subprocess.run() for live data collection
# - Reads static data.json as base, updates only live fields
```

**Systemd setup commands:**
```bash
# Create service
cat > /etc/systemd/system/dashboard-api.service << EOF
[Unit]
Description=Dashboard API — live data on demand
After=network.target docker.service

[Service]
Type=simple
ExecStart=/usr/bin/python3 /opt/scripts/dashboard_api.py
Restart=always
RestartSec=5
User=root

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
systemctl daemon-reload
systemctl enable dashboard-api.service
systemctl start dashboard-api.service
```

### 2. Caddy Reverse Proxy

**File:** `/etc/caddy/Caddyfile`

```caddy
http://:8085 {
    reverse_proxy /api/dashboard localhost:8768        # Live API
    handle_path /kanban* {
        root * /var/www/dashboard                        # Static dashboard
        file_server
    }
}
```

**Reload:**
```bash
caddy reload --config /etc/caddy/Caddyfile
```

### 3. Frontend (index.html)

**File:** `/var/www/dashboard/index.html`

**Data fetch (cache-busting):**
```javascript
fetch('/data.json?' + Date.now())
  .then(r => r.json())
  .then(data => { D = data; renderAll(); });
```

### 4. Tab-Bar Navigation Pattern (Mobile-First)

Preferred when user says UI is "too small" or "cluttered". Each tab = independent page with its own render function.

```html
<!-- Fixed tab bar at bottom -->
<div class="tab-bar">
  <button class="tab-btn active" data-tab="home" onclick="switchTab('home')">
    <span class="ti">🏠</span><span>Главная</span>
  </button>
  <button class="tab-btn" data-tab="charts" onclick="switchTab('charts')">
    <span class="ti">📈</span><span>Графики</span>
  </button>
  <button class="tab-btn" data-tab="agents" onclick="switchTab('agents')">
    <span class="ti">🤖</span><span>Агенты</span>
  </button>
  <button class="tab-btn" data-tab="projects" onclick="switchTab('projects')">
    <span class="ti">📋</span><span>Проекты</span>
  </button>
  <button class="tab-btn" data-tab="more" onclick="switchTab('more')">
    <span class="ti">⚙️</span><span>Ещё</span>
  </button>
</div>

<!-- Each page is a div with id="page-{name}" -->
<div class="page active" id="page-home">...</div>
<div class="page" id="page-charts">...</div>
```

```css
.tab-bar {
  position: fixed; bottom: 0; left: 0; right: 0;
  background: white; display: flex;
  border-top: 1px solid #E2E8F0; z-index: 100;
  padding: 4px 0; padding-bottom: max(4px, env(safe-area-inset-bottom));
  justify-content: space-around;
}
.tab-btn {
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  padding: 6px 8px; border: none; background: none; font-size: 10px;
  color: #A0AEC0; cursor: pointer; min-width: 56px; border-radius: 8px;
}
.tab-btn .ti { font-size: 22px; line-height: 1; }
.tab-btn.active { color: #3182CE; background: #EBF8FF; }

.page { display: none; padding: 12px; max-width: 600px; margin: 0 auto; }
.page.active { display: block; }
```

```javascript
function switchTab(name) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('page-' + name).classList.add('active');
  document.querySelector(`.tab-btn[data-tab="${name}"]`).classList.add('active');
}
```

**Desktop adaptation:** On desktop (≥768px), the tab bar can sit in the page header instead of fixed at bottom:
```css
@media(min-width:768px) {
  body { padding-bottom: 0; }
  .tab-bar { position: static; border-top: none; border-radius: 14px;
             margin-bottom: 14px; padding: 6px; gap: 4px; }
  .tab-btn { flex-direction: row; font-size: 13px; gap: 6px; }
  .tab-btn .ti { font-size: 18px; }
  .page { max-width: 800px; }
}
```

### 5. Health Cards Grid Pattern

Use a 2×3 grid on mobile (not horizontal scroll — user reported that as "too small"):

```css
.h-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
@media(min-width:768px) { .h-grid { grid-template-columns: 1fr 1fr 1fr; } }
```

Each card: icon (24px) → label → value (24px, bold) → sub-text → optional progress bar.

### 6. Canvas Sparkline Pattern (instead of Chart.js)

No CDN dependency. Draws directly on canvas. As historical data accumulates, the line becomes meaningful.

**Collector side — save history points:**
```python
def save_history(data):
    point = {
        "t": data["updated_at"],
        "cpu": cpu_pct,   # load/cores * 100, explained as informational
        "ram": ram_val,   # GiB
        "disk": disk_val  # percentage
    }
    history = json.load(open(HISTORY_PATH)) if os.path.exists(HISTORY_PATH) else []
    history.append(point)
    if len(history) > MAX_POINTS:  # 288 = 24h at 5min intervals
        history = history[-MAX_POINTS:]
    json.dump(history, open(HISTORY_PATH, 'w'))
```

**Frontend — Canvas sparkline:**
```javascript
function drawSparkline(canvasId, key, label, colors) {
  const canvas = document.getElementById(canvasId);
  const ctx = canvas.getContext('2d');
  const w = canvas.width = canvas.clientWidth * devicePixelRatio;
  const h = canvas.height = canvas.clientHeight * devicePixelRatio;
  ctx.scale(devicePixelRatio, devicePixelRatio);

  const values = history.map(p => p[key]);
  const min = Math.min(...values), max = Math.max(...values), range = max - min || 1;

  // Area fill (gradient)
  ctx.beginPath();
  values.forEach((v, i) => {
    const x = pad + (cw - pad*2) * (i / (values.length-1));
    const y = pad + (ch - pad*2) * (1 - (v - min) / range);
    i === 0 ? ctx.moveTo(x, ch-pad) : ctx.lineTo(x, y);
  });
  ctx.lineTo(cw-pad, ch-pad);
  ctx.closePath();
  ctx.fillStyle = gradient;  // from colors[0]+'30' to colors[0]+'05'
  ctx.fill();

  // Line
  ctx.beginPath();
  values.forEach((v, i) => { ... lineTo(x, y) ... });
  ctx.strokeStyle = colors[0];
  ctx.lineWidth = 2;
  ctx.stroke();

  // Last value dot + label
  ctx.arc(lastX, lastY, 4, 0, Math.PI * 2);
  ctx.fillStyle = colors[0];
  ctx.fill();
  ctx.fillText(lastVal + (key === 'ram' ? 'GiB' : '%'), cw - pad - 10, pad + 12);
}
```

**Chart page layout — 3 chart boxes stacked vertically:**
```html
<div class="chart-grid">
  <div class="chart-box">
    <div class="ch-title">⚡ Загрузка CPU</div>
    <div class="ch-stats">Сейчас: 148% · Час назад: 165% · Точки: 42</div>
    <canvas id="cpuChart" style="width:100%;height:140px"></canvas>
  </div>
</div>
```

Draw charts only when the charts tab becomes active (not on load — saves CPU):
```javascript
if (name === 'charts') drawCharts();
```

### 7. Historical Data Collection Pattern

Store time-series data in `history.json` alongside `data.json`. Collector appends a point every run.

**Selection of metrics to track:**
- CPU load % (load_1 / cores * 100 — imperfect but trending is still useful)
- RAM used (GiB)
- Disk used (%)
- Agent count (for tracking scale changes)
- Container count
- Events today

**Frontend stats display:** show current vs 1-hour-ago comparison:
```javascript
const last = history[history.length-1];
const prev = history[Math.max(0, history.length-13)]; // ~1h at 5min
document.getElementById('cpuStats').textContent =
  `Сейчас: ${last.cpu}% · Час назад: ${prev.cpu}% · Точки: ${history.length}`;
```

**HTML canvas sizing fix:** Canvas must be sized explicitly for HiDPI screens:
```javascript
canvas.width = canvas.clientWidth * devicePixelRatio;
canvas.height = canvas.clientHeight * devicePixelRatio;
ctx.scale(devicePixelRatio, devicePixelRatio);
```

### 8. Collapsible Sections Pattern

```html
<div class="collapse-section">
  <div class="collapse-header" onclick="toggleCollapse(this)">
    ▶ Название секции
  </div>
  <div class="collapse-body">
    <!-- содержимое -->
  </div>
</div>
```

```javascript
function toggleCollapse(header) {
  const body = header.nextElementSibling;
  const chevron = header.querySelector('.chevron');
  body.classList.toggle('open');
  chevron.textContent = body.classList.contains('open') ? '▼' : '▶';
}
```

### 5. Info Modal Pattern

Two approaches — prefer **data-attribute** approach to avoid HTML attribute quoting bugs.

#### Approach A: Data-attribute (preferred — avoids onclick string escaping issues)

Store data in a JS array + `data-idx` attribute on the element, then look up on click:

```javascript
// Define data array with all fields:
const items = [
  {icon:'⚡', label:'CPU', val:'148%', tip:'cpu',
   desc:'Описание с\nпереносами\nстрoк — безопасно, т.к. не в HTML-атрибуте'}
];

// Render with data-idx:
el.innerHTML = items.map((h, i) => `
  <div class="health-item" data-idx="${i}" onclick="healthInfo(this)">...</div>
`).join('');
window._items = items;  // store for lookup

// Lookup function:
function healthInfo(el) {
  const idx = parseInt(el.dataset.idx);
  const h = window._items?.[idx];
  if (!h) return;
  infoModal(h.icon, h.label, 'Что это и зачем?',
    `<b>Текущее значение:</b> ${h.val}\n\n${HELP[h.tip]}\n\n${h.desc}`);
}
```

**Why this matters:** inline `onclick='fn("text with \n newlines")'` breaks HTML because `\n` in an HTML attribute is illegal. The data-attribute pattern avoids this entirely.

#### Approach B: Inline (simple items only)

Only safe for short, single-line values:

```javascript
function showInfoModal(icon, title, description, value) {
  // Create modal overlay with:
  // - Icon + title at top
  // - Current value highlighted
  // - Explanation text in Russian
  // - Close button ✕
  // Close handlers: click outside, Escape key, ✕ button
}
```

#### Bottom-sheet modal for mobile

On mobile (< 768px), modals should slide up from the bottom, not appear centered:

```css
.modal-overlay {
  align-items: flex-end;  /* bottom on mobile */
}
.modal {
  border-radius: 16px 16px 0 0;
  animation: slideUp 0.2s ease;
}
@keyframes slideUp {
  from { transform: translateY(100%); }
  to { transform: translateY(0); }
}

@media (min-width: 768px) {
  .modal-overlay {
    align-items: center;  /* centered on desktop */
  }
  .modal {
    border-radius: 16px;
  }
}
```

#### HELP dictionary pattern (plain-language explanations)

Instead of inline descriptions, maintain a dictionary object with plain-language analogies for each metric:

```javascript
const HELP = {
  cpu: 'Показывает загрузку процессора (CPU) в процентах. ' +
       'Если значение постоянно выше 80% — сервер перегружен.',
  ram: 'RAM — это «рабочий стол» сервера. Чем больше свободно — ' +
       'тем быстрее работают программы. Своп — это «ящик стола», ' +
       'куда убирают лишнее, когда на столе нет места.',
  disk: 'Диск — это «шкаф для документов». Когда он заполняется, ' +
        'новые «бумаги» некуда класть.',
  docker: 'Docker-контейнер — это изолированная программа. ' +
           'Если он упал (не "Up") — сайт или сервис не работает.',
  failed: 'Упавшие задачи — те, которые не смогли выполниться ' +
           'автоматически. Если их больше 0 — нужно разобраться.'
};
```

Call from healthInfo: `infoModal(h.icon, h.label, 'Что это и зачем?', HELP[h.tip] || h.desc)`

See `references/info-modal-descriptions.md` for the full Russian-language descriptions used in production, including the analogy-based style.

### CPU Load — Real Percent Calculation

**Do NOT use load average for CPU gauge.** The formula `load_1 / cores * 100` produces inflated values (e.g. 6.89/4*100=172%→capped100%) that mislead the user.

Use `/proc/stat` with a 0.5s sampling interval:

```python
with open("/proc/stat") as f:
    parts = f.readline().split()
prev_total = sum(int(p) for p in parts[1:])
prev_idle = int(parts[4])
time.sleep(0.5)
with open("/proc/stat") as f:
    parts = f.readline().split()
curr_total = sum(int(p) for p in parts[1:])
curr_idle = int(parts[4])
total_delta = curr_total - prev_total
idle_delta = curr_idle - prev_idle
cpu_pct = round((1 - idle_delta / total_delta) * 100) if total_delta > 0 else 0
```

Keep load average values only for a `load_detail` informational field.

### Sidebar Navigation Pattern

Fixed left sidebar with burger button + overlay, for both mobile and desktop.

```html
<!-- Burger button (fixed top-left) -->
<button class="burger-btn" onclick="toggleSidebar()" aria-label="Меню">
  <span></span><span></span><span></span>
</button>

<!-- Overlay (click to close) -->
<div class="sidebar-overlay" onclick="toggleSidebar()"></div>

<!-- Sidebar panel -->
<div class="sidebar">
  <div class="slogo">🏢 Название <span>v2.0</span></div>
  <div class="sitem active" onclick="scrollToSection('healthSec',this)"><span>🟢</span> Здоровье</div>
  <div class="sitem" onclick="scrollToSection('agentsSec',this)"><span>🤖</span> Агенты</div>
  <div class="sitem" onclick="scrollToSection('serverSec',this)"><span>🖥️</span> Сервер</div>
  <!-- ... more items ... -->
</div>
```

```css
.sidebar {
  position: fixed; top: 0; left: -240px; width: 240px; height: 100%;
  background: white; z-index: 200; box-shadow: 2px 0 12px rgba(0,0,0,0.12);
  transition: left 0.25s ease; overflow-y: auto;
}
.sidebar.open { left: 0; }
.sidebar-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.35); z-index: 150; }
.sidebar-overlay.show { display: block; }
.sidebar .sitem {
  display: flex; align-items: center; gap: 10px; padding: 12px 16px; font-size: 14px;
  color: #4A5568; cursor: pointer; transition: all 0.15s; border-left: 3px solid transparent;
}
.sidebar .sitem:hover { background: #F7FAFC; color: #2D3748; }
.sidebar .sitem.active { background: #EBF8FF; color: #2B6CB0; border-left-color: #3182CE; font-weight: 600; }

.burger-btn {
  position: fixed; top: 12px; left: 12px; z-index: 100; width: 36px; height: 36px;
  background: white; border-radius: 10px; border: none; box-shadow: 0 1px 4px rgba(0,0,0,0.1);
  cursor: pointer; display: flex; flex-direction: column; align-items: center;
  justify-content: center; gap: 4px;
}
.burger-btn span { display: block; width: 18px; height: 2px; background: #4A5568; border-radius: 1px; transition: all 0.25s; }
.burger-btn.open span:nth-child(1) { transform: rotate(45deg) translate(4.2px,4.2px); }
.burger-btn.open span:nth-child(2) { opacity: 0; }
.burger-btn.open span:nth-child(3) { transform: rotate(-45deg) translate(4.2px,-4.2px); }
```

```javascript
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('sideOverlay').classList.toggle('show');
  document.getElementById('burgerBtn').classList.toggle('open');
}
function scrollToSection(id, el) {
  document.querySelectorAll('.sitem').forEach(s => s.classList.remove('active'));
  el.classList.add('active');
  document.getElementById(id).scrollIntoView({behavior:'smooth', block:'start'});
  toggleSidebar();  // close on mobile after nav
}
```

Each content section needs `scroll-margin-top` to offset the fixed header:
```html
<div id="healthSec" style="scroll-margin-top:60px">...</div>
```

### Mobile Responsive Breakpoints

```css
/* Tablet / small desktop */
@media (max-width: 900px) {
  .metrics-grid { grid-template-columns: repeat(2, 1fr); }
  .sidebar { display: none; }  /* shown via burger */
  .main { padding: 16px; }
}

/* Phone */
@media (max-width: 500px) {
  .metrics-grid { grid-template-columns: repeat(1, 1fr); }
  .kanban-scroll { flex-wrap: nowrap; overflow-x: auto; }
  .collapse-header { font-size: 14px; padding: 10px 12px; }
}
```

## Simple Python API + systemd (no Caddy)

For lightweight dashboards that don't need a reverse proxy, serve FastAPI directly via uvicorn on a bare port with systemd.

### Pattern

```python
# main.py — single-file FastAPI
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Simple Dashboard")

@app.get("/api/health")
def health():
    return {"status": "ok"}

# Serve frontend
app.mount("/", StaticFiles(directory="static", html=True), name="frontend")

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=7777)
```

### systemd service

```ini
[Unit]
Description=Dashboard — Python API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/dashboard
ExecStart=/usr/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 7777
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# Install
cp dashboard.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable dashboard.service
systemctl start dashboard.service

# Verify
curl -s http://localhost:7777/api/health
```

### Project structure

```
/opt/dashboard/
├── main.py              # FastAPI app
├── database.py          # SQLite helpers
├── requirements.txt
├── static/
│   └── index.html       # Single-page frontend
└── .env                 # Config
```

### systemd service with EnvironmentFile (for passwords)

When the dashboard needs a password (via env var), store it in a separate `.env` file:

```ini
[Unit]
Description=Dashboard — Python API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/dashboard
EnvironmentFile=/opt/dashboard/.env
ExecStart=/usr/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 7777
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Then create `.env`:
```bash
echo -e 'DASHBOARD_USER=ace\nDASHBOARD_PASS=2026' > /opt/dashboard/.env
chmod 600 /opt/dashboard/.env
```

**Key behaviors:**
- Env vars from `EnvironmentFile` are loaded BEFORE `ExecStart`
- `chmod 600` keeps passwords readable only by root
- Update the .env → `systemctl restart dashboard.service` to apply
- Not checked in to git — keep it server-local

### Pitfalls

- **No Caddy means direct port exposure** — ensure the port is free (ss -tlnp | grep PORT) and not conflicting with other services
- **uvicorn single process** — for high traffic, add workers: `uvicorn main:app --workers 4` or use gunicorn
- **Static files path** — FastAPI's StaticFiles mounts at root; if your API routes conflict with file names, use a path prefix: `app.mount("/static", StaticFiles(directory="static"), name="static")` and serve HTML at `/` manually

## Telegram Bot + Dashboard Backend Integration

Pattern for connecting a Telegram bot (aiogram) to a FastAPI dashboard backend, with NLP and vision capabilities.

### Architecture

```
Telegram user ↔ aiogram Bot ↔ FastAPI API (port 7777) ↔ SQLite
                              ↕
                         DeepSeek (NLP) / Gemini (Vision)
```

### Bot structure

```
bot-project/
├── main.py          # aiogram: dispatcher, handlers, commands
├── config.py        # BOT_TOKEN, API keys, GROUP_ID
├── nlp.py           # DeepSeek API — parse free-text intent
├── vision.py        # Gemini Flash — scan receipts from photos
├── Dockerfile
└── docker-compose.yml
```

### NLP pattern (DeepSeek)

Use DeepSeek Chat (cheap, ~$0.14/M tokens) to parse free-form text into structured intents:

```python
async def parse_message(text: str) -> dict:
    """Определяет намерение пользователя"""
    response = await openai_post(
        model="deepseek-chat",
        system_prompt="Ты — ассистент. Определи тип: task|transaction|question|reminder. Верни JSON.",
        user_message=text,
        temperature=0.1
    )
    return json.loads(parse_json_from_response(response))
```

Return JSON shapes:
- `{"type": "transaction", "data": {"is_expense": true, "amount": 3500, "category": "продукты", ...}}`
- `{"type": "task", "data": {"title": "Купить лампочки", "priority": "medium", "due_date": ""}}`
- `{"type": "question", "data": {"question": "сколько денег?"}}`

### Vision pattern (Gemini Flash — free tier)

Use Google Gemini Flash for receipt scanning. Free tier: 60 RPM, handles daily receipt volume easily.

```python
async def scan_receipt(image_bytes: bytes) -> dict:
    image_b64 = base64.b64encode(image_bytes).decode()
    response = await google_post(
        url="https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
        payload={
            "contents": [{"parts": [
                {"text": "Распознай чек. Верни JSON со store, amount, items[], category"},
                {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}}
            ]}]
        }
    )
    return parse_json(response)
```

### Quick command recognition (no LLM needed)

For common questions, use keyword matching before calling the LLM — saves tokens and latency:

```python
lower = text.lower()
if any(q in lower for q in ["сколько денег", "мой баланс"]):
    return await show_balance()
if "могу" in lower and "купить" in lower:
    return await analyze_purchase(text)
```

### Fallback chaining

If DeepSeek API is down (common — see [DeepSeek Status](https://status.deepseek.com)), fall back to:
1. Gemini Flash (for both NLP and vision)
2. Keyword-based rules (for basic commands)
3. "Не понял, попробуй написать проще" message

Log which provider was used for observability.

### Docker deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python3", "main.py"]
```

```yaml
version: '3'
services:
  bot:
    build: .
    env_file: .env
    restart: always
    network_mode: host  # to reach localhost:7777
```

### Free/cheap API keys

| Provider | Cost | Limit | Setup |
|----------|------|-------|-------|
| DeepSeek | ~$0.14/M tokens | 500M free on registration | platform.deepseek.com/api_keys |
| Gemini Flash | Free | 60 RPM, 1000/day | aistudio.google.com/apikey |
| Telegram Bot | Free | Unlimited | @BotFather |

## File Locations

| File | Path | Purpose |
|------|------|---------|
| Dashboard HTML | `/opt/data/dashboard/index.html` (container) → `/var/www/dashboard/index.html` (host via SCP) | Main frontend |
| Dashboard data | `/opt/data/dashboard/data.json` (container) → `/var/www/dashboard/data.json` (host via SCP) | Static agent + project + server data |
| Caddy config | `/etc/caddy/Caddyfile` (host) | Reverse proxy, `/kanban*` → `/var/www/dashboard/` |
| Access URL | `http://91.132.57.16:8085/kanban` | Public dashboard |

**Update flow:**
```bash
# 1. Edit files in container
# 2. Copy to host
scp -i /opt/data/home/.ssh/id_ed25519 /opt/data/dashboard/index.html root@172.17.0.1:/var/www/dashboard/
scp -i /opt/data/home/.ssh/id_ed25519 /opt/data/dashboard/data.json root@172.17.0.1:/var/www/dashboard/

# 3. Verify
curl -s -o /dev/null -w "%{http_code}" http://91.132.57.16:8085/kanban/
```

**Note:** Old paths `/opt/scripts/dashboard_api.py`, `/etc/systemd/system/dashboard-api.service`, and `/var/www/dashboard/prototype.html` no longer exist (cleaned up during disk maintenance).

## Steps for a New Dashboard Project

1. **Audit current state** — view existing dashboard, read data sources, understand structure
2. **Write plan** — save to `.hermes/plans/` with scope, roles, acceptance criteria
3. **Deploy RLM Business Analyst first** — Before any design work, run RLM (business analyst) to determine what metrics to track. Give them full business context: server, agents, projects, pipeline, finances, cron, mechanisms. Ask them to produce:
   - Business-critical vs nice-to-have metrics, categorized
   - 3-layer dashboard structure (Стратегический/Тактический/Операционный)
   - What goes on main page vs secondary pages
   - Gap analysis: what metrics need to be added
   - See reference: `references/rlm-business-analysis-example.md` for the format
4. **Design: Excalidraw mockup for approval** — Based on RLM analysis, create visual mockup. Include ALL indicators (completeness principle). Upload and share link + screenshot.
5. **DO NOT start coding until design is approved!** — User explicitly said: "сначала картинку для согласования внешнего вида после этого будем программировать"
6. **Implement** — Use approved design + RLM analysis as reference
7. **Verify result** — open URL, check browser console (0 errors), inspect all pages/sidebar
8. **Iterate on feedback** — capture user preferences in this skill

### Excalidraw Mockup Checklist

- Include ALL indicators the page needs (completeness principle)
- Show both mobile and desktop layouts if different
- Color palette: light bg (#F5F7FA), white cards, blue accent (#3182CE)
- Each interactive element labeled with what info modal says
- Sidebar: 3 groups with section headers (Мониторинг/Бизнес/Админ)
- Upload and share link: `python3 skills/creative/excalidraw/scripts/upload.py path/to/mockup.excalidraw`

## Reference Files

- references/info-modal-descriptions.md — 18 Russian descriptions for metric cards (RAM, CPU, disk, projects, agents, etc.).
- references/mobile-tab-bar-implementation.md — Tab-bar dashboard implementation (5 tabs, Canvas sparklines, health cards, modal patterns, failure modes).
- references/collector-pattern-cron-sync.md — Cron-driven collector + SCP sync implementation.
- references/dashboard-structure-plan.md — Complete sidebar menu structure (11 items, 3 groups), data sources, design tokens, and UX rules for the Бизнес-Машина dashboard.

## Pattern: Cron-Driven Collector + SCP Sync

When the dashboard is hosted on a static file server (Caddy `file_server`) and you can't/don't want a Python HTTP API process on the host, use a **cron-driven collector** that gathers live data and writes it to `data.json`, then SCPs it to the host.

### When to use

| Dimension | On-Demand API (Python HTTP server) | Cron Collector (this) |
|---|---|---|
| Resources | Python process always running | No persistent process |
| Freshness | On every page load | Every 5 min (configurable) |
| Complexity | systemd + port + Caddy reverse_proxy | collector.py + cron + SCP |
| Dependencies | Python on host | SSH access to host |
| Best for | Frequent access, heavy data | Static hosting, simple needs |

See `references/collector-pattern-cron-sync.md` for the full implementation.

### Collector structure

```python
def gather_server():    # free, df, uptime, /proc/loadavg, nproc
def gather_host():      # SSH: docker ps/stats, free, df on host  
def gather_hermes():    # ps aux: NO s6-supervise/sleep/ps noise — only python3, node, chrome
def gather_state():     # opportunities.json, failed_tasks, agent_performance, system_events
def sync_to_host():     # SCP data.json + index.html → host, then chmod 644
```

**Key pattern — filtering Hermes processes:** when collecting processes, use a targeted grep to exclude s6-supervise, sleep, ps, bash noise:

```python
# GOOD — only significant processes:
raw = sh("ps aux | grep -E '(python3.*hermes|python3.*gateway|python3.*collector|node .*yonote|chrome-headless|agent-browser)' | grep -v grep")

# BAD — catches s6-supervise, s6-log, sleep, ps aux itself:
raw = sh("ps aux | grep -E '(hermes|gateway)' | grep -v grep")
```

### Health Row Pattern (8 indicators)

Display real-time status as a horizontal scrollable row, each with colored dot (green/yellow/red):

1. **CPU** — Load/cores*100 (red > 90%, yellow > 70%)
2. **Host CPU** — same from host SSH
3. **RAM** — used amount
4. **Диск** — used % (red > 90%, yellow > 75%)
5. **Docker** — running/total (yellow if 0 running)
6. **Opportunity** — pipeline count
7. **Failed tasks** — red if > 0
8. **Events** — system events today

### Business Pipeline Pattern

Grid-3 with key metrics + clickable opportunity cards.

### Docker Grouping Pattern

Group containers by project name prefix using a simple if/else chain.

### SCP Sync + Permissions

Files SCP'd as root:root get 600 permissions — Caddy needs 644. Run `chmod` after sync.

### Cron Job (Hermes)

Link script to `~/.hermes/scripts/`, then create no_agent cron with schedule every 5m.

### Client-Side Auto-Refresh

Use `setInterval` with cache-busting `?`+Date.now() to poll data.json.

## Pitfalls

- **Always test on mobile viewport** — desktop-first breaks on phone
- **User hates dark themes** — NEVER use dark/black backgrounds, always light/soft colors
- **User prefers sidebar, not tab bar** — See <Guide: Sidebar vs Tab Bar>. When user says "всё мелко, свалили в кучу" don't automatically switch to tab-bar. Instead: add section groups to sidebar, make items larger, ensure page completeness.
- **Tab bar for mobile as LAST RESORT** — Only if user explicitly rejects sidebar after the grouping fix.
- **Centering: don't use `display:flex;justify-content:center` on body** when sidebar is position:fixed. The fixed sidebar breaks out of the flex flow. Use a wrapper div instead: `.main-wrap { max-width: 960px; margin: 0 auto; min-height: 100vh; }` wrapping all content.
- **Excalidraw alignment** — Users notice misalignment, even small pixel offsets. Center blocks within their parent containers using calculated x-positions.
- **Render charts on tab switch only** — Don't draw charts on load; draw them only when user clicks the charts tab. Saves CPU on mobile.
- **Canvas HiDPI** — Always apply `canvas.width = clientWidth * devicePixelRatio` and `ctx.scale(dpr, dpr)` or charts look blurry on Retina screens.
- **History needs >2 points** — Before drawing a sparkline, check `history.length >= 3`. Show placeholder text otherwise.
- **Design before code** — Always get Excalidraw mockup approved before writing production code. User said: "сначала картинку для согласования внешнего вида после этого будем программировать".
- **Verify file writes over SSH** — subagents can't write_file to remote paths, use cat/SSH heredoc
- **Backup before replace** — always `cp index.html index.html.bak` before overwriting
- **Check console errors** — browser may load but JS errors can break all interactivity
- **Chart.js requires canvas sizing** — set explicit width/height on chart canvases, especially in collapsed sections
- **Info modals need mobile-friendly close** — ✕ button + click-outside + Escape; small X targets fail on touch
- **Font sizes collapse on mobile** — check that rem/px values don't make text unreadable at 375px viewport
- **Live API must handle errors gracefully** — if data collection fails, return partial data + error status, not a crash
- **SCP permissions trap** — files SCP'd from root@host get 600 (-rw-------) permissions. Caddy (`file_server`) needs 644. Always `chmod` after sync
- **Inline onclick with multi-line strings breaks HTML** — `onclick='fn("text\nwith\nnewlines")'` is invalid HTML. Use data-attribute pattern instead
- **data.json cache on host** — Caddy's `file_server` may cache old index.html. Always append cache-busting query param: `fetch('data.json?'+Date.now())`
