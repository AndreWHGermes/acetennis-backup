# Dashboard Server Metrics — Tracking & Tooltips

Added 19.06.2026. The dashboard at `/opt/data/dashboard-project/index.html` (deployed to `/var/www/dashboard/` on host, served at `:8085/office/`) tracks server health.

## Metrics Tracked (Сервер → Ресурсы)

| Metric | Source | Danger zone |
|--------|--------|------------|
| RAM | /proc/meminfo | >80% |
| Диск | df -BG / | >90% |
| CPU | /proc/loadavg | >80% sustained |
| Память Hermes | memory tool | >80% |
| State.db | file size | >500 MB |
| Docker | `docker system df` via SSH | >40 GB overlay2 |
| Inodes | df -i / | >80% |

## Collector

Script: `/opt/data/scripts/collect-metrics.py`. Cron: every 5 min.
Deploys to `/var/www/dashboard/data.json` via sshpass.

### Preserved fields (not overwritten)
products, agents, projects, kanban, schemas, members, toolGroups, connectionGroups, progress, phases, masterChecklist, agentCategories, globalPlan, memory

### Adding a new metric
1. Add `get_*()` function to collector
2. Add field to `data['server']` dict
3. Render in `renderServer()` in dashboard HTML
4. Add tooltip with `<span class="info-dot" data-tip="...">i</span>`

## Tooltip Pattern

CSS: `#infoTooltip` — `position:fixed; left:50%; transform:translateX(-50%)` for horizontal centering.
JS: on `mouseover`/`touchstart` on `.info-dot` → set `tip.style.top = rect.bottom + 10` for vertical position under the clicked row.
