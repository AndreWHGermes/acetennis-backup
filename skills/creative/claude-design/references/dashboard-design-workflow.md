# Dashboard Design Workflow

## When to use this pattern

A business dashboard needs to be built or redesigned. The user has existing data (API or static JSON), wants a multi-agent design sprint, and expects a working HTML artifact delivered to their server.

## Multi-agent sprint pattern

Use `delegate_task` with parallel `tasks` to run analyst + designer simultaneously, then a sequential third task for the programmer.

### Phase 1: Analyse (business analyst)

Context to pass to the analyst subagent:

```
Ты бизнес-аналитик. Нужно проанализировать текущий дашборд и написать requirements.md.

Данные: fetch('/api/dashboard') возвращает JSON с секциями: server, stats, progress, agents, projects, kanban, finance, products, members, connections, schemas.

Структура дашборда:
- 9-10 вкладок (Сводка, Офис, Задачи/Канбан, Проекты, Финансы, Инструменты, Подключения, Схемы, Команда, Система)
- Статистика: карточки метрик
- Канбан: backlog → todo → in_progress → review → done
- Финансы: расходы на LLM по моделям
- Сервер: RAM, диск, CPU, Docker, uptime
- Агенты: список AI-агентов со статусами

Что сделать:
1. Посмотреть текущую страницу в браузере
2. Прочитать структуру данных (data.json, API)
3. Определить: какие разделы нужны, чего не хватает, что лишнее
4. Написать requirements.md с user stories, приоритетами (P0-P3), ролями пользователей
```

### Phase 2: Design (UI/UX designer)

Context to pass to the designer subagent:

```
Ты UI/UX дизайнер. Нужен прототип дашборда.

Ключевые требования:
- Светлая тема (НЕ тёмная!). Фон #F5F7FA, карточки #FFFFFF, текст #2D3748
- Акцент: синий #3182CE + бирюзовый #4FD1C5
- Mobile-first: скрытый сайдбар с ☰ бургером, 2 колонки на телефоне
- Всего 10 вкладок (создать прототип для каждой или сделать SPA с переключением)
- Chart.js графики: линейный (активность по дням), пончик (распределение), радар (нагрузка)
- Collapsible секции (▶/▼) для группировки информации
- Карточки кликабельны — при нажатии info-modal с пояснением "что это и зачем"
- Канбан с фильтрами (по проекту, агенту, приоритету)

Чего НЕ делать:
- Не использовать чёрные/тёмные фоны
- Не делать шрифты мельче 14px
- Не использовать фиолетовые акценты
- Не копировать Stripe/Linear тёмные темы

Технически: создай self-contained HTML (CSS+JS внутри, Chart.js CDN), сохрани на сервере.
```

### Phase 3: Implement (programmer)

Context to pass to the programmer subagent:

```
Нужно реализовать дашборд.

Уже есть:
1. requirements.md — требования аналитика
2. prototype.html — дизайн-прототип (бери его как основу)
3. dashboard_api.py — сервер, отдающий live данные через /api/dashboard
4. Старый index.html (сохрани как .bak перед заменой)

Что сделать:
1. Прочитать prototype.html и взять из него дизайн/стили/графики
2. Прочитать requirements.md для списка обязательных разделов
3. Создать index.html с живыми данными из fetch('/api/dashboard')
4. Сохранить старый как index.html.bak
5. Проверить: открыть в браузере, 0 ошибок в консоли
6. Проверить mobile — открой инструменты разработчика на 375px

Важно: все данные уже в API — ничего не выдумывай, используй D.XXX из JSON ответа
```

## Color palette that worked

```
--bg:           #F5F7FA    (фон страницы)
--card-bg:      #FFFFFF    (карточки)
--text:         #2D3748    (основной текст)
--text-muted:   #718096    (второстепенный)
--accent:       #3182CE    (синий акцент)
--accent2:      #4FD1C5    (бирюзовый, второстепенный)
--border:       #E2E8F0    (границы)
--success:      #38A169    (зелёный)
--warning:      #D69E2E    (жёлтый)
--danger:       #E53E3E    (красный)
```

## Key UI patterns

### Collapsible sections
Each major block is a `<div class="collapse-section">` with a clickable header containing ▶/▼ chevron. Only the first section (overview/dashboard) is open by default. Implement with pure CSS `max-height` transition or JS class toggle.

### Info modals on click
Each stat card has a `data-info` attribute with an explanation. On click → show a modal overlay with:
- Title (from the card label)
- Current value (live data)
- Explanation in simple Russian (no technical jargon)
- Close on ✕, click-outside, or Escape

Example explanations:
- RAM: "Оперативная память сервера. Чем больше свободно — тем быстрее работают агенты."
- CPU: "Загрузка процессора. Если выше 80% постоянно — сервер перегружен."
- Disk: "Свободное место на диске. Важно для хранения данных и образов Docker."
- Agents: "Агенты — это AI-помощники, каждый отвечает за свою задачу."

### Live data architecture
```
Browser ──fetch('/api/dashboard')──→ Caddy ──reverse_proxy──→ Python HTTP server (port 8768)
                                                                   │
                                                            reads base data.json
                                                            overrides server metrics live
                                                                   │
                                                            returns full merged JSON
```

The Python server (`dashboard_api.py`):
- Loads the static `data.json` as base
- Replaces the `server` section with live data (RAM, disk, CPU, Docker, uptime)
- Returns the complete merged JSON
- Runs as a systemd service (`dashboard-api.service`) on the Docker host
- Zero cron overhead — only runs when someone visits the dashboard

## Naming convention

Use a clear hierarchy in the sidebar:
```
[Logo/Icon]
Dashboard Name (e.g. "Дашборд Офис")
Subtitle (e.g. "Показатели")
```

Browser title: `Dashboard Name — Business Name`

If renaming mid-project, update: (1) `<title>`, (2) sidebar brand name, (3) sidebar subtitle/version text. Strip version numbers like "v4" once the dashboard is stable.

## Handling the design feedback loop

Users typically request 2-3 rounds of visual tweaks after the first delivery. The most common corrections in order:

1. **Theme color** — dark → light (or adjust accent). Default to light.
2. **Font size** — too small. Default to 16px base, 15px menu, 20px numbers, 24px headers.
3. **Mobile layout** — too cramped or too spaced. Use media queries at 900px and 500px.
4. **Card sizing** — unequal heights. Use `> * { height: 100% }` on grid containers.
5. **Explanations** — user wants info on click. Add info-modal to every stat card.

To reduce iteration, ask or assume ALL five defaults on the first delivery. Multi-agent sprints (analyst → designer → programmer) make iteration expensive (3 delegate_task calls per round), so getting closer on pass 1 matters.

## Pitfalls

| Pitfall | Workaround |
|---------|------------|
| **Dark theme rejected** | Always default to light/soft theme for business dashboards. Dark themes cause complete rework. |
| **User looks on phone, not desktop** | Test at 375px before showing the user. Make sidebar hidden with hamburger. |
| **Font too small** | Base font 16px minimum. Menu items 15px+. Card numbers 20px+. Headers 24px. |
| **Static JSON not updating** | Use API layer that merges static config + live metrics on each request. |
| **Chart.js not loading on first render** | Call chart initialization inside a `setTimeout` or after DOM render completes. |
| **All cards same size needed** | Use `display: grid; grid-template-columns: repeat(auto-fill, ...)` with `> * { height: 100% }` on grid children. |
| **User wants explanations on cards** | Add info-modal on click for every stat card. Write explanations in simple language. |
