# Business Metrics Framework for Dashboards

Source: RLM Analyst analysis for project «Бизнес-Машина» (June 2026).

## Three Layers of Dashboard

| Layer | Question | Audience | Time |
|-------|----------|----------|------|
| Strategic (Main Page) | "Is the business healthy?" | Business owner | 5-10s |
| Tactical (Sub-pages) | "What needs attention?" | Owner + team | 1-2 min |
| Operational (Technical) | "What broke?" | Orchestrator agent | on-demand |

## Metric Categories

### A — Financial Efficiency (🔴 Critical)
- Daily/weekly/monthly costs by source (API, server, domains)
- Budget vs actual
- Total monthly spend
- ROI per project (project income / project cost)
- Cost per agent invocation

### B — Project Progress (🔴 Critical)
- Done/total tasks per project with progress bar
- Business status: revenue-generating / in development / paused / frozen
- Days since last activity (alert if >7)
- Blockers: stalled tasks

### C — Agent Performance (🟡 High)
- Online/offline status
- Tasks completed today vs total
- Success rate (% of successful tasks)
- Idle agents (on-demand not used >7 days)
- Average task completion time

### D — Opportunity Pipeline (🟡 High)
- Stage counts: Scout → RLM → Approve → Reject
- Stage conversion rates (%)
- Average time from idea to approve
- Average Score per period
- Top-3 reject reasons

### E — System Health (🟢 Baseline)
- CPU/RAM/Disk (live + 24h trend)
- Docker containers (total/running)
- Backups (last run, size, status)
- Failed tasks (count, reasons)
- Recovery rate
- Events per day

## Common User Preferences (Андрей)

- **Navigation:** Left sidebar, NOT bottom tabs
- **All metrics visible:** Main page shows 6-8 KPI cards immediately
- **Light theme:** #F5F7FA background, white cards, blue #3182CE accent
- **Progress bars** on CPU, disk, project progress
- **Every metric clickable** with explanation "что это и зачем"
- **Mobile-first:** 16px+ fonts, 44px+ touch targets
- **Business language,** not technical jargon
- **Русский язык** для всего интерфейса
