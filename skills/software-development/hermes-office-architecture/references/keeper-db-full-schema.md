# Полная схема БД business_machine (снята 21.06.2026)

Все таблицы проверены через `\d` на рабочем PostgreSQL. Контейнер: `acetennis-hasura_acetennis-postgres`.

## agent_events — очередь событий
```
Column       |           Type           | Nullable |                 Default
id           | integer                  | not null | nextval('agent_events_id_seq')
agent_id     | integer                  |          |
project_id   | integer                  |          |
event_type   | text                     | not null |
payload      | jsonb                    |          |
created_at   | timestamp with time zone |          | now()
processed    | boolean                  |          | false
```
PK: id. Нет внешних ключей. Индекс: `agent_events_pkey`.

## agents — реестр агентов
```
Column         |           Type           | Nullable | Default
id             | integer                  | not null | nextval('agents_id_seq')
name           | text                     | not null |
emoji          | text                     |          |
role           | text                     |          |
profile_name   | text                     |          |
status         | text                     |          | 'active'
last_heartbeat | timestamp with time zone |          |
created_at     | timestamp with time zone |          | now()
```
PK: id. UNIQUE: name, profile_name. Индексы: `agents_pkey`, `agents_name_key`, `agents_profile_name_key`.

## projects — проекты
```
Column       |           Type           | Nullable | Default
id           | integer                  | not null | nextval('projects_id_seq')
name         | text                     | not null |
description  | text                     |          |
status       | text                     |          | 'active'
created_at   | timestamp with time zone |          | now()
updated_at   | timestamp with time zone |          | now()
```
PK: id. Ссылаются: finance, metrics, tasks (все через FK project_id → projects(id)).

## metrics — метрики проектов
```
Column       |           Type           | Nullable | Default
id           | integer                  | not null | nextval('metrics_id_seq')
project_id   | integer                  |          |
metric_name  | text                     | not null |
metric_value | numeric                  |          |
recorded_at  | timestamp with time zone |          | now()
```
PK: id. FK: project_id → projects(id).

## skills_registry — Шкаф навыков (он же Свод правил)
```
Column      |           Type           | Nullable | Default
id          | integer                  | not null | nextval('skills_registry_id_seq')
name        | text                     | not null |
type        | text                     | not null |
status      | text                     |          | 'active'
agent_id    | integer                  |          |
prompt_ref  | text                     |          |
metrics_ref | text                     |          |
created_at  | timestamp with time zone |          | now()
updated_at  | timestamp with time zone |          | now()
```
PK: id. UNIQUE: name.

**Значения type:** `subagent`, `protocol`, `skill`, `engine`, `rule`
**Значения status:** `active`, `proposed`, `deprecated`

### Использование как Свода правил
Отдельной таблицы `rules` **нет** (проверено `\d rules` — relation not found).
Якоря (`event_type='anchor'`) и правила поведения сохраняются в `skills_registry`:
- `type = 'rule'`
- `name` — краткое имя правила
- `prompt_ref` — текст правила
- `metrics_ref` — контекст/источник (например, `anchor from agent_events #N`)

## tasks — задачи
```
Column       |           Type           | Nullable | Default
id           | integer                  | not null | nextval('tasks_id_seq')
project_id   | integer                  |          |
title        | text                     | not null |
status       | text                     |          | 'pending'
created_at   | timestamp with time zone |          | now()
updated_at   | timestamp with time zone |          | now()
```
PK: id. FK: project_id → projects(id).

## finance — финансы
```
Column       |           Type           | Nullable | Default
id           | integer                  | not null | nextval('finance_id_seq')
project_id   | integer                  |          |
amount       | numeric                  | not null |
type         | text                     | not null |  -- 'income' | 'expense'
description  | text                     |          |
recorded_at  | timestamp with time zone |          | now()
```
PK: id. FK: project_id → projects(id).
