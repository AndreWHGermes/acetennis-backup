# Dashboard Deployment Guide

How to serve the Hermes web dashboard externally and deploy the custom Business Machine interface.

## Hermes Built-in Dashboard

Start: `hermes dashboard --skip-build --host 0.0.0.0 --port 9119 --no-open --insecure`

- Uses prebuilt dist at `/opt/hermes/hermes_cli/web_dist/`
- Default port 9119
- `--insecure` required for non-localhost binds
- Web UI source at `/opt/hermes/web/` (React + TypeScript, needs `npm run build`)

## Russian Language

Dashboard has built-in i18n with full Russian translation (702 lines in `ru.ts`). Switch via "Switch language" button in sidebar footer. Saves to localStorage.

## Caddy Port Conflict (PITFALL)

**Problem:** Caddy treats ports used with `tls internal` anywhere in the config as TLS-only globally. Serving HTTP on the same port returns 400.

**Fix:** Use a different port not referenced in any `tls internal` block. E.g. use port 8085 instead of 8080 if n8n or budibase already use 8080 with TLS.

## Custom Business Machine Dashboard

Deployed at: `/var/www/dashboard/index.html` on host

Served via Caddy: `http://hermes.91.132.57.16.nip.io:8085/office/`

Self-contained HTML with CSS/JS. No build step. Sections:
- 📊 Главная — global progress, checklist, roadmap
- 🏢 Офис — agent hierarchy with modal popups
- 📋 Задачи — Kanban board
- 📦 Проекты — expandable project list
- 📚 Шкаф — skills catalog
- 🔌 Входы/Выходы — connections
- 💾 Сервер — resources and ports

Update by editing the HTML file and re-uploading via SSH.

## Development Workflow: Mockup → Brief → Cloud Code → Verify

The custom dashboard was built via:

1. **User generates design mockups** (external image generator) — 7 desktop screens + 1 mobile
2. **Hermes writes design brief** — `dashboard-brief.md` with exact specs from mockups
3. **Cloud Code renders** — reads brief + CLAUDE.md, builds `/opt/data/dashboard-project/index.html`
4. **Hermes verifies** — cross-checks against brief: all blocks present, interactive features work

### PITFALL: Cloud Code ≠ pixel-perfect

Cloud Code produces functional code but often misses visual polish (spacing, hover effects, mobile layout details). Always verify against the design brief — not just "does it load" but "does it match every block in the brief."

Key files:
- `/opt/data/dashboard-project/dashboard-brief.md` — full T3 with design system, all 8 screens, data schema
- `/opt/data/dashboard-project/CLAUDE.md` — Cloud Code instructions (roles, SSH deploy, incremental steps)
- `/opt/data/dashboard-project/index.html` — single-file dashboard (~2859 lines)

Deploy: `cat .../index.html | sshpass -p '@ceTenn1s' ssh root@91.132.57.16 "cat > /var/www/dashboard/index.html"`

## Domain Plan

| Domain | Purpose |
|---|---|
| `gptconnect.tw1.ru` | Dashboard (future: subdomain `dashboard.gptconnect.tw1.ru`) |
| `spbstairs.info` | Product: Stairs CRM |
| Future domains | Tennis, Marketplaces, China projects |
