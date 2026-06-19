# Dashboard Brief Template — Cloud Code Handoff

> Use this template when handing off a multi-screen dashboard spec to Cloud Code.
> Saved from: Бизнес-Машина dashboard session, 16.06.2026.

## When to use

User says: «собери дашборд», «сделай админку», «визуализируй проект», and the spec is complex enough (>5 screens, data model, design system) that Cloud Code needs the full picture.

## Template structure

1. **Стек** — explicit table of choices + rationale. Pure HTML/CSS/JS is the default for Hermes dashboards (zero deps, instant deploy).
2. **Дизайн-система** — CSS custom properties block. Colors, radii, shadows, fonts.
3. **HTML-структура** — ASCII diagram of sidebar + main layout.
4. **Поэкранная спецификация** — each screen with labeled blocks (Блок А, Блок Б...), exact content, data source.
5. **Файл данных** — `var D = {...}` JS object with ALL static data. Dashboard works offline.
6. **Anti-slop rules** — what NOT to add (charts, gradients, fake data, CDN deps, dark theme).
7. **Деплой** — exact SSH commands for the target server.

## Key decisions encoded

- Pure HTML + CSS + vanilla JS, one file, zero dependencies
- System font stack (no Google Fonts)
- CSS Grid layout: sidebar 240px + main
- localStorage for tab state
- `data-tab` attributes for vanilla JS routing
- Mobile: bottom nav bar at ≤768px
- Blue accent #0052CC on white/light-gray background

## Cloud Code handoff pattern

1. Write the brief to `specs/dashboard-brief.md`
2. Create `CLAUDE.md` in project dir with roles, server access, rules
3. Launch Cloud Code: "Read the brief. Decompose into N steps. Write plan.md."
4. Cloud Code self-decomposes → writes plan.md
5. Execute step by step: Cloud Code builds → deploys via SSH → curl-verifies
6. Orchestrator (Hermes) verifies after each step

## Real example

Full brief at `/opt/data/specs/dashboard-brief.md` (18.5KB, 8 screens).
Cloud Code plan at `/opt/data/dashboard-project/plan.md` (7 steps).

## Правила генерации JS для Cloud Code (ЖЁСТКО)

Cloud Code (Claude Code + DeepSeek) систематически ломает `onclick` при использовании template literals. **Всегда добавлять этот блок в бриф:**

```
- НИКОГДА не использовать template literals (`` ` ``) для onclick/onchange
- Все обработчики — ТОЛЬКО через конкатенацию: 'onclick="fn(' + i + ')"'
- Запрещено смешивать синтаксисы: '...' + `` `...` ``
- После генерации: sed -n '/<script>/,/<\/script>/p' index.html | sed '1d;$d' | node -c
- grep -n "\\\\' +" index.html — не должно быть совпадений
```

Детальный разбор бага и паттерны исправления: `references/cloud-code-js-pitfalls.md`.
