# project-launch-example.md

Full walkthrough of launching a business project in the Business Machine system.

## Session context

- User: Андрей Вишня (Russian)
- System: Hermes Agent + multi-agent profiles + JSON state files
- Prior state: system at ~75% — 4 issues needed fixing before first project

## Bootstrap fixes (pre-launch)

### 1. Dead cron jobs removed

4 jobs with `last_status=error` and missing scripts:
- `dashboard-sync` (collect-metrics.py)
- `vault-watchdog` (vault-watchdog.sh)
- `innovation_collector` (innovation_collector.py)
- `keeper-chronicle` (keeper-chronicle.sh)

**Commands:** `cronjob(action='list')` → identify by status → `cronjob(action='remove', job_id=...)`

### 2. PostgreSQL → JSON in SOUL.md

**keeper/SOUL.md fixes:**
- `agent_events WHERE processed = false` → `/opt/data/state/system_events.log` + `project_state.json`
- `Дамп PostgreSQL` → `Бэкап JSON-файлов состояния из /opt/data/state/`
- `читай agent_events` → `читай /opt/data/state/system_events.log`

**scout/SOUL.md fixes:**
- `PostgreSQL: business_machine (...)` → `JSON-файлы: /opt/data/state/project_state.json, opportunities.json`
- `Конфиг БД .../db_config.sh` → `Skills Registry: через keeper (Хранителя)`

### 3. Event sourcing wired into profiles

Added to 9 profiles (keeper, scout, cto, chief-programmer, designer, copywriter, rlm-analyst, synthesizer, critic):

```markdown
## Логирование
После выполнения задачи вызови /opt/data/scripts/log_event.sh с параметрами события (тип, описание, результат).
```

Not added to master-keys (security agent should not log).

## Opportunity → Active Project pipeline

### Create opportunity

```json
{
  "id": "opp_wood_toys_20260623",
  "title": "Интернет-магазин деревянных конструкторов",
  "score": 85, "type": "business", "status": "proposed"
}
```

Event: `bash log_event.sh "opportunity_created" "..." "score=85"`

### Parallel research (delegate_task)

| Agent | Goal | Toolsets | Results |
|-------|------|----------|---------|
| **Scout** | Find 5 competitors + prices + USP | `web` | Woodfun, Woodland, Лесовичок, EcoWood, Ugears |
| **Analyst** | Build unit economics + risk | `web` | AOV=2200₽, LTV/CAC=3.6, ROMI=260%, BEP=70/mo |

### HITL approval → activate

Ask via `clarify`, then update project_state.json:
- `status: "active"`, `phase: "kickoff"`, `next_action: "kickoff_meeting"`
- opportunity `status: "approved"`

Events:
```bash
bash log_event.sh "project_created" "..." "status=planning,risk=35,health=85"
bash log_event.sh "project_activated" "..." "status=active,phase=kickoff"
```
