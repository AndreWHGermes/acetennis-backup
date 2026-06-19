# Session 2026-06-12: CRM Лестницы — Full Implementation

## Context
Built a complete CRM SPA for a stair-building business. User (Андрей) wanted a "Бизнес-машина" — automated lead-to-completion tracking for custom staircase orders.

## Architecture Choices

- **Stack:** Pure HTML/CSS/JS SPA — no build step, no dependencies. Two files: core-data.js (data) + index.html (SPA).
- **Theme:** Light theme (user preference for business tools)
- **Mobile-first:** 390px base, adapts to desktop
- **Storage:** Prototype uses in-memory arrays; localStorage ready for Phase 2
- **Delivery:** Docker container (nginx:alpine) behind Caddy with HTTPS

## What Was Built

### Files
- `/opt/data/stairs-miniapp/v3/core-data.js` — 17KB, 174 lines: all 8 entity arrays + 14 statuses + status order
- `/opt/data/stairs-miniapp/v3/index.html` — 40KB, 838 lines: complete SPA

### Features
- Kanban board with 14 columns + drag-and-drop
- Table view with sortable columns + filters + search
- Client card modal with 4 tabs (Main/Finance/Tasks/History)
- Role switcher (5 roles: admin/manager/surveyor/manufacturer/partner)
- Role-based data filtering (each role sees only relevant stages)
- Finance dashboard (total sums, breakdown per participant)
- Gantt chart (60-day timeline, color-coded bars)
- Admin panel (user management, commissions)
- User profile / personal cabinet (my clients, my earnings)
- Global stats bar (auto-updates on filter/role change)

### Key Technical Decisions

1. **Data layer separated from UI** — core-data.js has ALL data arrays. index.html only has rendering logic. This let Hermes write the data and Cloud Code patch the UI separately.

2. **Finance auto-generation** — `generateDealFinance()` creates 3 payment stages per deal from `prepaymentPercent`, with commission splits per role.

3. **Role filtering via STATUS_ORDER** — each role's allowed status range is defined by index slicing on the ordered status array. Clean, no hardcoded status lists per role.

4. **Drag-and-drop on native HTML5 DnD** — `dragstart` on cards, `dragover/drop` on `.kanban-cards` container, status update + re-render on drop.

5. **Tab switching via data attributes** — `data-tab="name"` on tab elements, matched by `dataset.tab`, not by textContent.includes(emoji).

## Deployment

On host 91.132.57.16:
- Container: `stairs-crm` (nginx:alpine, :8086, network: stairs-docker_stairs_net)
- Caddy: `app.spbstairs.info` → reverse_proxy 127.0.0.1:8086
- Files on host: `/root/stairs-crm/`

## Cloud Code Collaboration Pattern

- **What worked:** Cloud Code patching specific functions (fix drag-drop, add Gantt, fix tab switching)
- **What failed:** Cloud Code writing the first draft (>180K input tokens, timed out)
- **Lesson:** Hermes writes the scaffold (core-data.js + first index.html draft), Cloud Code patches/refines
- **37 patch iterations** in a single delegate_task call — Cloud Code made 37 edit-and-verify cycles

## Known Gaps (next iterations)

- No Telegram Login Widget auth yet (Phase 2)
- No real backend (Phase 2 — FastAPI or PHP)
- No localStorage persistence (Phase 2)
- No real calculator integration (Phase 2 — connect stair_math.py)
- No document upload (Phase 2)
- No notifications / reminders (Phase 2)
