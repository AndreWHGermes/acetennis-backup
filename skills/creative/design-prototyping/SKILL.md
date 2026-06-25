---
name: design-prototyping
description: Full-cycle design prototyping for business UIs — research, business analysis, mockup, approval, then build. NOT for throwaway sketches (use `sketch`) or one-off HTML dumps (use `claude-design`). This skill is the *process* of designing complex business dashboards and admin panels.
version: 1.0.0
author: Hermes Agent
triggers:
  - user asks to design a dashboard, admin panel, or business UI
  - user wants a mockup or prototype before coding
  - user says "сначала дизайн, потом код"
  - user says "покажи как это будет выглядеть"
  - user says "сделай макет для согласования"
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [design, prototyping, mockup, business-ui, dashboard, ux, approval-workflow]
    related_skills: [excalidraw, claude-design, architecture-diagram, popular-web-designs]
---

# Design Prototyping Skill

## When to use

User asks for a new UI (dashboard, admin panel, landing page, analytics view) and the design is non-trivial — multiple pages, complex data, business metrics, or user preferences around layout. **Do NOT jump to code.** Follow the full cycle below.

## The Cycle (5 phases)

### Phase 1: RESEARCH (Scout)
Do NOT design from imagination. Find real references:

- Search for **best dashboard designs**, **admin panel UIs**, **data visualization examples** from 2025-2026
- Look for: KPI card layouts, sidebar navigation patterns, chart placements, mobile adaptations, color schemes
- Collect 5-7 specific examples with descriptions of what works
- Reference skills: `popular-web-designs`, web search

**Output:** structured reference list with links and UI takeaways

### Phase 2: ANALYZE (RLM / Business Analysis)
Before mocking up, determine WHAT to show:

- Identify the **business goals** — what questions should the dashboard answer?
- Categorize metrics: financial (critical), operational (high), technical (baseline)
- Determine **3 layers**: strategic (5-10s glance), tactical (1-2min review), operational (debugging)
- Define page structure: what goes on main page vs sub-pages
- Use `delegate_task` with RLM-style analysis instructions

**Output:** structured requirements: categories → metrics → page layout

### Phase 3: MOCKUP (Excalidraw)
Create a visual prototype. Do NOT write code yet.

- Use **Excalidraw** — hand-drawn style, easy to iterate, shareable link
- Show: sidebar navigation (users strongly prefer **left sidebar** over bottom tabs), KPI cards, charts, lists
- Include real data examples (use actual metrics from the system)
- Make it large enough to read: fonts 12-26px, cards 120-180px
- Keep colors: light theme (#F5F7FA bg, white cards), accent blue #3182CE + teal #4FD1C5

**Output:** `.excalidraw` file + uploaded shareable link to excalidraw.com

### Phase 4: APPROVAL (Present)
Present the mockup for user feedback BEFORE coding.

- Send the Excalidraw link + screenshot
- Describe the structure section by section
- Ask: "Что нужно изменить? Добавить/убрать блоки, цвета, расположение?"
- Iterate until user says "да, делай" or "собирай"

### Phase 5: BUILD (Implement)
Only now write the actual HTML/CSS/JS.

- Use the mockup as the visual spec
- Prioritize mobile-first: 16px+ fonts, 44px+ touch targets, sidebar as overlay on mobile
- Every metric card should be clickable with an info modal explaining "что это и зачем"
- Embed auto-refresh (every 5 min) and live data from API/JSON

---

## User Preferences (this user — Андрей)

**Navigation:** Left sidebar menu strongly preferred over bottom tab bar
**Metrics:** ALL business metrics visible on main page, not hidden. Technical metrics on separate pages.
**Visual:** Light theme (#F5F7FA), large readable fonts (16px+), blue #3182CE accent, progress bars on KPI cards
**Process:** Must see mockup before code. "Сначала картинку, потом программировать."
**Language:** Russian interface, business terms in plain language with explanations on click

## Business Metrics Categories (from RLM analysis)

| Priority | Category | Examples |
|----------|----------|---------|
| 🔴 Critical | Financial | Daily/weekly costs, budget vs actual, ROI per project, total monthly |
| 🔴 Critical | Project Progress | Done/total per project, days since last activity, blockers |
| 🟡 High | Agent Performance | Online/offline, tasks completed, idle agents, success rate |
| 🟡 High | Pipeline | Ideas pipeline: Scout→RLM→Approve, conversion rate, avg Score |
| 🟢 Baseline | System Health | CPU/RAM/disk, Docker, backups, uptime, failed tasks |

## Mobile Adaptation

- Sidebar: hidden by default, opens via ☰ burger button, overlay with backdrop
- KPI grid: 2 columns on mobile, 3+ on desktop
- Charts: full-width, 120px height on mobile
- All touch targets: minimum 44px
- Font base: 16px, never below 14px

## Pitfalls

- **Never build without mockup approval.** User will reject. Always go Research → Analyze → Mockup → Approve → Build.
- **Don't use bottom tab bars** for complex dashboards — user prefers left sidebar.
- **Don't hide metrics behind tabs.** Main page should show 4-8 key KPI cards immediately.
- **Don't skip RLM/business analysis.** Technical metrics alone are not enough. User wants business KPIs.
- **Don't use dark themes.** User explicitly prefers light theme only.
- **Don't use tiny fonts.** 16px base minimum.
- **Not a `sketch` task.** If user wants throwaway HTML to compare variants, use `sketch` instead. This skill is for the full design process.
- **Not a `claude-design` task alone.** `claude-design` handles HTML artifacts. This skill precedes it — the mockup comes first, then implementation.
