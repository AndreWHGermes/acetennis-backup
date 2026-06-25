# Design Quality Failure Patterns — 24 June 2026

## Three independent failure modes found during Padel School project

### Failure A: Knowledge exists but is not accessible to agents
- Golden Library was EMPTY (no Stripe/Linear/Apple reference files)
- 3-level reference system existed only as TEXT in SOUL.md
- Agents cannot "look at Stripe" — they can only read "look at Stripe"
- `/opt/data/design/references/` was EMPTY — no screenshots saved

**Fix:** Created 5 reference files at `/opt/data/golden-library/sites/*.md`

### Failure B: Feedback loop is broken
- Designer had `applied_next_time: false` TWICE (scores 4.5 and 6.5) — nobody detected it
- Low Critic scores were NOT written to `agent_ratings.json`

**Fix:** Added blocking rules to Critic SOUL

### Failure C: Pipeline doesn't enforce quality
- `chains.json` had 1 chain with `uses: 0` — never used
- Orchestrator delegated tasks without checking output quality

**Fix:** Delegation context now includes rules as first 500 chars

### Failure D: Orchestrator bypasses pipeline entirely (Aimo, 24 June 2026)
See SKILL.md pitfall 0.3

---

## New failures found during Klubnika project (24 June 2026)

### Failure E: Form is a stub — no backend
**Симптом:** handleForm() просто прячет форму, данные не отправляются. Лиды теряются.
**Проверка:** Critic Technical + Master Keys проверяют: есть ли реальный endpoint у формы?
**Записано:** pitfall 0.13 в SKILL.md

### Failure F: Port collision between projects
**Симптом:** Новый проект перезаписал Caddy-блок старого проекта, сайт упал.
**Проверка:** Перед выбором порта — grep в Caddyfile + ss на хосте.
**Записано:** pitfall 0.12 в SKILL.md

### Failure G: No security audit before site delivery
**Симптом:** Сайт выдан без проверки безопасности — XSS в форме, нет CSP, нет favicon.
**Исправление:** Добавлена Фаза 3.6 — обязательные параллельные проверки Master Keys + Critic Technical перед выдачей.
**Записано:** Фаза 3.6 в SKILL.md

### Failure H: Missing SEO meta tags
**Симптом:** У сайта нет `<meta name="description">`, Open Graph тегов, canonical. При расшаривании в соцсетях — пустой блок.
**Исправление:** Critic Technical проверяет SEO-категорию (0-10 баллов). Проходной ≥36/60.
**Записано:** Фаза 3.6 в SKILL.md