# Полная схема БД business_machine (реальная, от 20.06.2026)

Получено через `\d <table>` на рабочем PostgreSQL.

## skills_registry

```
Column       | Type                   | Default
id           | integer (PK)           | nextval('skills_registry_id_seq')
name         | text, NOT NULL         |
type         | text, NOT NULL         |
status       | text                   | 'active'::text
agent_id     | integer                |
prompt_ref   | text                   |
metrics_ref  | text                   |
created_at   | timestamptz            | now()
updated_at   | timestamptz            | now()
Indexes:
  "skills_registry_pkey" PRIMARY KEY, btree (id)
  "skills_registry_name_key" UNIQUE CONSTRAINT, btree (name)
```

**Значения type:** `subagent`, `protocol`, `skill`, `engine`
**Значения status:** `active`, `proposed`, `deprecated`

**Важно:** НЕТ колонок `description`, `source_url`, `category`, `skill_name` — они были в старых черновиках SOUL.md.

## agent_events

```
Column       | Type                     | Default
id           | integer (PK)             | nextval(...)
agent_id     | integer, nullable        |
project_id   | integer, nullable        |
event_type   | text, NOT NULL           |
payload      | jsonb, nullable          |
created_at   | timestamptz              | now()
processed    | boolean                  | false
```

## metrics

```
Column        | Type
id            | integer (PK)
project_id    | integer
metric_name   | text
metric_value  | numeric
recorded_at   | timestamptz
```

## projects

```
Column        | Type
id            | integer (PK)
name          | text
status        | text
```

## agents

```
Column        | Type
id            | integer (PK)
name          | text
role          | text
status        | text
profile       | text
created_at    | timestamptz
```

## finance

```
Column        | Type
id            | integer (PK)
date          | date
provider      | text
model         | text
tokens_in     | bigint
tokens_out    | bigint
cost_rub      | numeric
task          | text
created_at    | timestamptz
```
