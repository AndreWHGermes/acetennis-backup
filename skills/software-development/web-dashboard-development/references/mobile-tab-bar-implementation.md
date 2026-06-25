# Mobile Tab-Bar Dashboard — Implementation Reference

This reference documents the full tab-bar dashboard implementation that emerged from a FAIL→FIX cycle where the user reported "всё мелко, свалили в кучу" and "прошлая версия была нагляднее удобнее" for a sidebar-based design.

## The UX Principle

When a user with a mobile-first mindset says a dashboard is "too small and cluttered", the problem is not the colors or fonts — it's **information density**. The fix is not to make fonts bigger, but to **split content into focused views** (tabs), each showing only what fits on one screen.

## Architecture

```
collector.py (cron every 5min)
  ├── gather_server()      — free, df, uptime, loadavg from container
  ├── gather_host()        — SSH to host for docker stats, host metrics
  ├── gather_hermes()      — ps aux (filtered, no s6 noise)
  ├── gather_state()       — state/ files: opportunities, failed tasks, performance
  ├── save_history()       — append time-series point to history.json
  ├── write data.json      — all current data
  └── sync_to_host()       — SCP to Caddy host /var/www/dashboard/
```

## Tab Structure

5 tabs, hardcoded in HTML, each with its own render function:

| Tab | Page ID | Content | Render function |
|-----|---------|---------|-----------------|
| 🏠 Главная | `page-home` | Health grid (6 cards), summary row, opportunities brief, events | `renderHome()` |
| 📈 Графики | `page-charts` | 3 Canvas sparkline charts (CPU, RAM, Disk) | `drawCharts()` |
| 🤖 Агенты | `page-agents` | 2-col grid of 10 agent cards | `renderAgents()` |
| 📋 Проекты | `page-projects` | Project list with progress bars | `renderProjects()` |
| ⚙️ Ещё | `page-more` | Docker, Finances, Cron, Mechanisms | `renderMore()` |

## Health Cards Visual Design

Each of 6 cards on the home tab:
- Icon (24px, emoji) at top
- Label (12px, muted)
- **Value** (24px, bold, #3182CE)
- Sub-text (11px, muted)
- Optional progress bar (3-4px, colored)

```html
<div class="h-card" onclick='infoModal(...)'>
  <div class="hc-icon">⚡</div>
  <div class="hc-label">Процессор</div>
  <div class="hc-value">148%</div>
  <div class="hc-sub">Ядер: 4 · Нагрузка 5.9</div>
  <div class="hc-bar"><div class="fill" style="width:148%"></div></div>
</div>
```

## Modal with Explanations

Every clickable element uses `infoModal(icon, title, subtitle, bodyHTML)`.

**For health items** — data-attribute lookup pattern:
```javascript
const healthItems = [...];  // stored on window._healthItems
// Render with data-idx:
html += `<div class="h-card" data-idx="${i}" onclick="healthInfo(this)">...</div>`;

function healthInfo(el) {
  const h = window._healthItems[el.dataset.idx];
  infoModal(h.icon, h.label, 'Что это и зачем?',
    `<b>Текущее значение:</b> ${h.val}\n\n${HELP[h.tip]}\n\n${h.desc}`);
}
```

**The HELP dictionary** (plain-language analogies for every metric):

```javascript
const HELP = {
  cpu: 'CPU — это мозг сервера. Если выше 80% — перегружен.',
  ram: 'RAM — рабочий стол сервера. Своп — ящик стола.',
  disk: 'Диск — шкаф для хранения. >85% — пора чистить.',
  docker: 'Docker-контейнер — изолированная программа. Не "Up" = не работает.',
  pipeline: 'Конвейер идей: Scout → RLM → утверждение. Больше идей = активнее бизнес.',
  agents: 'Агенты — команда ИИ-сотрудников. 24/7 или по запросу.',
  failed: 'Упавшие задачи. Если >0 — надо разбираться.',
  events: 'Лента активности Бизнес-Машины. Чем больше, тем активнее.'
};
```

## CSS Variables

```css
:root {
  --bg: #F5F7FA;
  --card: #FFFFFF;
  --text: #1A202C;
  --muted: #718096;
  --blue: #3182CE;
  --teal: #4FD1C5;
  --green: #38A169;
  --red: #E53E3E;
  --yellow: #ECC94B;
  --shadow: 0 2px 8px rgba(0,0,0,0.06);
  --radius: 14px;
}
```

## Failure Modes to Avoid

1. **Inline onclick with `\n` in strings** — breaks HTML because attributes can't contain literal newlines. Use data-attribute pattern.
2. **HiDPI canvas blur** — always apply `ctx.scale(devicePixelRatio, devicePixelRatio)` and size canvas by `clientWidth * dpr`.
3. **Tab-bar on desktop covers content** — on desktop ≥768px, make tab-bar `position: static` (not fixed), put it in the page flow as a horizontal row.
4. **History with 1-2 points shows useless chart** — show "Нужно больше данных (2+ точки)" until at least 3 points collected.
5. **SCP root:root files get 600 perms** — Caddy can't read them. Always `chmod 644` after sync.
6. **Caddy caches old index.html** — browser cache-busting doesn't help if Caddy file_server serves stale file. Check the actual Caddy root path matches where SCP sends files.
