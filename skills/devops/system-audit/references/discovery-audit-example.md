# Discovery Audit Example: Бизнес-Машина (Business Machine)

## Context

Real-world discovery audit performed 2026-06-23 on server 91.132.57.16 (acetennis.ru).
User request: "подключи сущность бизнес-аналитика, сделай исследование по теме 'бизнес машина' — все инструменты, как это работает с точки зрения бизнес-процесса."

## Infrastructure discovered

### Docker Host (SSH from container)
- OS: Ubuntu 22.04, 7.8 GB RAM, 79 GB disk (80% used)
- Reverse proxy: Caddy v2.11.3 (NOT Traefik — stale docs)
- Container orchestrator: Docker Swarm (acetennis stack) + Docker Compose (stairs stack)
- Docker networks: overlay/ingress (swarm) + bridge (stairs)

### Containers (10 running)
```
acetennis-hasura       (Hasura GraphQL)    — 231 MB
acetennis-app          (frontend)          — 128 MB
acetennis-backend      (Python backend)    — 60 MB
acetennis-redis        (Redis 5-alpine)    — 5 MB
acetennis-frontend     (frontend)          — 85 MB
acetennis-postgres     (PostgreSQL 16)     — 46 MB
hermes                 (Hermes Agent)      — 538 MB (13.5% CPU)
stairs-frontend        (nginx, :8760)      — 9 MB
stairs-php             (PHP 8.2 Apache)    — 25 MB
stairs-mysql           (MySQL 8.0, :3307)  — 387 MB
```

### Compose files discovered on host
```
/opt/ai-system/docker-compose.yml           → NocoDB (low-code DB)
/opt/ai-system/budibase/docker-compose.yaml → Budibase (low-code apps)
/root/acetennis-backend/docker-compose.yml  → Tennis backend
/root/acetennis-hasura/docker-compose.yml   → Tennis Hasura
/root/acetennis-app/docker-compose.yml      → Tennis app
/root/acetennis-frontend/docker-compose.yml → Tennis frontend
/root/stairs-crm/docker-compose.yml         → Stairs CRM v3
/root/stairs-docker/docker-compose.yml      → Stairs legacy
/root/screenshot-to-code/docker-compose.yml → AI design→code
```

### Caddy domains (13 entries)
```
robotgo.91.132.57.16.nip.io       → static files (robotgo)
sablino.91.132.57.16.nip.io        → static files (sablino landing)
robodog.91.132.57.16.nip.io:8085  → 172.17.0.4:8777 (RoboDog)
:8085                              → static + oauth-callback
spbstairs.info                     → 172.17.0.4:80 (stairs main site)
blog.spbstairs.info                → 172.17.0.4:80 (stairs blog)
www.spbstairs.info                 → 172.17.0.4:80
sablino.spbstairs.info             → static files (sablino)
crm-old.spbstairs.info             → localhost:8081 (old CRM)
crm.spbstairs.info                 → 172.17.0.4:8765 (new CRM)
app.spbstairs.info                 → localhost:8760 (app frontend)
mock.spbstairs.info                → localhost:8762 (mock service)
```

### Business projects mapped
| Project | Tech Stack | Status |
|---------|-----------|--------|
| Лестницы (stairs) | nginx+PHP+MySQL | ✅ Live (crm, blog, app) |
| Академия Тенниса | Hasura+Python+React+PostgreSQL | ✅ Live (swarm) |
| RoboDog | Static landing (rebranded) | ✅ Live |
| Wooden Toys Shop | Opportunity → kickoff | 🟡 In development |
| RobotGo | Static site | ✅ Live |

### Cron jobs (16 total)
| Category | Jobs | Schedule |
|----------|------|----------|
| Operational | server-watchdog, infra-monitor, recovery-worker | every 5 min |
| Agentic | Master-Keys (3:00), Keeper queue (30m, paused), Keeper backup (4:00), Scout (9+18), Scout design (Mon 10) | daily |
| Reports | daily-report (4:15), wiki-update (23:00), finance-collector (4:30), weekly-review (Sun 10) | daily/weekly |
| Watchdog | andre-stair-watchdog (3m), infra-monitor (5m) | high freq |

### Agent profiles with task stats
| Agent | Tasks | Status |
|-------|-------|--------|
| Scout | 1 | ✅ Active |
| Analyst | 1 | ✅ Active |
| CTO | 0 | 🟡 Idle |
| Designer | 0 | 🟡 Idle |
| Copywriter | 0 | 🟡 Idle |
| Chief-Programmer | 0 | 🟡 Idle |
| Critic | 0 | 🟡 Idle |
| Keeper | 0 | 🟡 Idle |
| Master-Keys | 0 | 🟡 Idle (cron only) |
| Synthesizer | 0 | 🟡 Idle |

### AI/low-code tools
- NocoDB (port 8081) — low-code database
- Budibase (full stack in compose) — low-code apps with LiteLLM AI
- Screenshot-to-Code — design→code AI tool
- Legacy Telegram bot (bot_dual.py) — OpenRouter + DeepSeek

### Key business metrics (from project_state.json)
- Active project: "Магазин деревянных конструкторов"
- Phase: kickoff
- Avg check: 2,200 ₽, Margin: 50%, CAC: 550 ₽, LTV: 1,980 ₽
- LTV/CAC: 3.6, ROMI: 2.6
- Break-even: 70 orders (154,000 ₽)
- Startup budget: 187K–382K ₽, Payback: 6 months

## Key findings documented in the final report

1. **Multi-layer architecture**: Infrastructure → Business Projects → AI Orchestrator → Multi-Agent System → Low-Code → Knowledge Base
2. **Conveyor gap**: Most agents (6 of 10) have 0 completed tasks — pipeline not closed
3. **Memory staleness**: Memory mentioned "Traefik" but actual reverse proxy is Caddy
4. **Stopped containers**: hermes-gateway (5 GB) + old image (3.6 GB) taking disk
5. **Cron health**: Most cron jobs are ok; event queue paused; weekly review errors

## Output produced

Full structured report with sections:
- Стратегический контекст (strategic context)
- Карта всех инструментов (tool map by layer)
- Бизнес-процессы (business processes with flow chart + cron table)
- Финансовый анализ (unit economics)
- Узкие места и рекомендации (8-item prioritized table)
- Вывод (synthesis: what the system IS as a whole)
