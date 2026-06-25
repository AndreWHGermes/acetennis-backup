# Dashboard Structure Plan — Бизнес-Машина

## Menu Structure (sidebar left, 3 groups)

### 📊 МОНИТОРИНГ
| Page | Indicators |
|------|-----------|
| 🏠 Главная | 8 KPI cards (CPU, RAM, Disk, Agents active, Ideas, Docker, Errors, Events), server summary row, recent opportunities, recent activity |
| 📈 Графики | 3 Canvas sparkline charts (CPU %, RAM GiB, Disk % over 24h) with current-vs-hour-ago comparison |
| 🖥️ Сервер | Full server metrics: RAM total/used/avail, Disk total/used/free/%, CPU load (1/5/15), Swap, Uptime, Cores, Host metrics (SSH), Hermes CPU/RAM |
| 🐳 Docker | 11 containers grouped by project: Traefik (🌐), Теннис (🎾), Лестницы (🪜), Hermes (🧠), Прочее. Each: name, status, ports, uptime |

### 💼 БИЗНЕС
| Page | Indicators |
|------|-----------|
| 🤖 Агенты | 10 agents in grid (2-col mobile, 3-col desktop). Each: emoji, name, role, mode (always-on/on-demand), RAM, colored status dot (green/yellow) |
| 🔬 Конвейер | Pipeline: total opportunities, proposed/approved/rejected counts, avg Score, Scout tasks done, RLM tasks done, list of ideas with score badges |
| 📋 Проекты | 5 projects: Лестницы, Теннис, RoboDog, VPN, Hermes. Each: status badge, tech, progress bar (done/tasks), site link |

### ⚙️ АДМИН
| Page | Indicators |
|------|-----------|
| ⏰ Cron-задачи | All cron jobs: name, schedule, type badge (no_agent/profile/LLM), last run (relative), status (ok/error), enabled flag |
| 💰 Финансы | DeepSeek API ($0.50/day), Gemini (free), Hetzner (€8/mo), Domain (~700₽/yr), SSL (free). Total per month |
| 📊 Активность | Events today count, failed tasks count (with recovery queue status), agent performance (tasks completed, success score, last activity per agent) |
| ⚙️ Система | Mechanisms: Pipeline, HITL, Event Sourcing, Recovery Queue, Dashboard. Each with status dot (active/ready/pending) and description |

## Data Sources (collector.py)

All data is collected by `collector.py` (cron every 5min) into `data.json` + `history.json`:

| Source | Method |
|--------|--------|
| Container metrics | `free -h`, `df -h`, `/proc/loadavg`, `nproc`, `uptime -p` |
| Host metrics | SSH to root@172.17.0.1: `free`, `df`, `docker ps --format`, `docker stats --no-stream` |
| Hermes processes | `ps aux \| grep -E '(python3.*hermes\|python3.*gateway\|node\|chrome-headless)' \| grep -v grep` |
| State files | `/opt/data/state/opportunities.json`, `failed_tasks.json`, `agent_performance.json`, `system_events.log` |
| Cron jobs | `cronjob list` API (via Hermes state) |
| History | Appends CPU%/RAM/Disk point every run, max 288 points (24h at 5min) |

## Design Tokens

- Background: #F5F7FA
- Cards: #FFFFFF
- Text: #1A202C
- Muted text: #718096
- Primary accent: #3182CE
- Secondary accent: #4FD1C5
- Success: #38A169
- Error: #E53E3E
- Warning: #ECC94B
- Shadow: 0 2px 8px rgba(0,0,0,0.06)
- Radius: 14px (large cards), 10px (small items)
- Font: system-ui, base 16px

## Key UX Rules

1. Sidebar left with burger menu on mobile (not tab bar at bottom)
2. ALL indicators visible on their respective page (completeness)
3. Every element is clickable → info modal with "what is this and why" explanation
4. Color coding: green=ok, yellow=warning, red=critical
5. Progress bars on CPU, RAM, Disk, Projects
6. Light theme only
7. Auto-refresh every 5 minutes
