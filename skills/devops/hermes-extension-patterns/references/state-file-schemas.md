# State File Schemas for Hermes Native Architecture

All files live in `/opt/data/state/`. JSON files use standard JSON format with 2-space indent.

## 1. project_state.json

```json
{
  "projects": {
    "stairs_crm": {
      "name": "CRM Лестницы v4.0",
      "status": "active",
      "created_at": "2026-05-20T10:00:00Z",
      "updated_at": "2026-06-22T12:00:00Z"
    }
  }
}
```

Fields:
- `projects` — object with project IDs as keys
- Each project: `name` (string), `status` (active|paused|completed|archived), `created_at`, `updated_at`

## 2. opportunities.json

```json
{
  "opportunities": [
    {
      "id": "opp_20260622_191349",
      "title": "Найти 5 конкурентов для ниши деревянных лестниц",
      "description": "Тестовое задание для проверки контура Скаут→Аналитик",
      "score": 75,
      "type": "research",
      "status": "proposed",
      "created_at": "2026-06-22T19:13:49Z",
      "hitl_sent": false
    }
  ]
}
```

Fields:
- `id` — unique ID with timestamp
- `title` — short description
- `description` — full description
- `score` — 0-100 opportunity score (threshold for action: >60)
- `type` — research|update|feature|bugfix
- `status` — proposed|approved|rejected|deployed
- `created_at` — ISO timestamp
- `hitl_sent` — boolean, whether Telegram HITL was triggered

## 3. agent_performance.json

```json
{
  "agents": {
    "scout": {
      "tasks_completed": 1,
      "acceptance_rate": 0.0,
      "avg_cost_rub": 0.0,
      "avg_time_sec": 0,
      "success_score": 85,
      "last_updated": "2026-06-22T19:13:49Z"
    },
    "analyst": {
      "tasks_completed": 1,
      "acceptance_rate": 100.0,
      "avg_cost_rub": 0.0,
      "avg_time_sec": 0,
      "success_score": 0,
      "last_updated": "2026-06-22T19:13:49Z"
    },
    "cto": { "tasks_completed": 0, "acceptance_rate": 0.0, "avg_cost_rub": 0.0, "avg_time_sec": 0, "success_score": 0, "last_updated": "" },
    "copywriter": { "tasks_completed": 0, "acceptance_rate": 0.0, "avg_cost_rub": 0.0, "avg_time_sec": 0, "success_score": 0, "last_updated": "" },
    "designer": { "tasks_completed": 0, "acceptance_rate": 0.0, "avg_cost_rub": 0.0, "avg_time_sec": 0, "success_score": 0, "last_updated": "" },
    "keeper": { "tasks_completed": 0, "acceptance_rate": 0.0, "avg_cost_rub": 0.0, "avg_time_sec": 0, "success_score": 0, "last_updated": "" },
    "critic": { "tasks_completed": 0, "acceptance_rate": 0.0, "avg_cost_rub": 0.0, "avg_time_sec": 0, "success_score": 0, "last_updated": "" },
    "synthesizer": { "tasks_completed": 0, "acceptance_rate": 0.0, "avg_cost_rub": 0.0, "avg_time_sec": 0, "success_score": 0, "last_updated": "" }
  }
}
```

Agent metrics:
- `tasks_completed` — total completed
- `acceptance_rate` — % of tasks accepted on first review
- `avg_cost_rub` — average cost in rubles
- `avg_time_sec` — average execution time in seconds
- `success_score` — 0-100 quality score
- `last_updated` — ISO timestamp of last activity

## 4. system_events.log

Append-only JSON array (one object per line after initialization):

```json
[
  {"event_type": "migration_start", "entity_type": "system", "entity_id": "hermes_native_v2", "payload": {"phase": "migration_v2.0", "status": "in_progress"}, "created_at": "2026-06-22T19:13:49Z"},
  {"event_type": "status_change", "entity_type": "project", "entity_id": "stairs_crm", "payload": {"from": "development", "to": "production"}, "created_at": "2026-06-22T19:13:49Z"}
]
```

Event types:
- `migration_start` / `migration_complete` — system migration events
- `status_change` — entity status transitions
- `opportunity_created` — new opportunities
- `hitl_sent` / `hitl_approved` / `hitl_rejected` — HITL lifecycle
- `recovery_check` / `task_retried` / `task_dead` — recovery queue events
- `infra_check` — infrastructure monitor results
- `profile_created` / `profile_updated` — agent profile changes

## 5. failed_tasks.json

```json
{
  "failed": [
    {
      "id": "task_1",
      "description": "Deploy WordPress theme",
      "status": "retrying",
      "retries": 2,
      "max_retries": 3,
      "last_error": "Timeout connecting to server",
      "last_retry": "2026-06-22T19:15:00Z",
      "created_at": "2026-06-22T18:00:00Z"
    }
  ]
}
```

Task statuses:
- `failed` — initial state after first failure
- `retrying` — recovery worker has incremented retry count
- `dead` — exceeded max_retries, will not retry

## Initialization Commands

```python
import json

# project_state.json
with open('/opt/data/state/project_state.json', 'w') as f:
    json.dump({"projects": {}}, f, indent=2)

# opportunities.json
with open('/opt/data/state/opportunities.json', 'w') as f:
    json.dump({"opportunities": []}, f, indent=2)

# agent_performance.json
agents = ["scout","analyst","cto","copywriter","designer","keeper","critic","synthesizer"]
perf = {"agents": {}}
for a in agents:
    perf["agents"][a] = {"tasks_completed":0,"acceptance_rate":0.0,"avg_cost_rub":0.0,"avg_time_sec":0,"success_score":0,"last_updated":""}
with open('/opt/data/state/agent_performance.json', 'w') as f:
    json.dump(perf, f, indent=2, ensure_ascii=False)

# system_events.log
with open('/opt/data/state/system_events.log', 'w') as f:
    f.write("[]\n")

# failed_tasks.json
with open('/opt/data/state/failed_tasks.json', 'w') as f:
    json.dump({"failed": []}, f, indent=2)
```
