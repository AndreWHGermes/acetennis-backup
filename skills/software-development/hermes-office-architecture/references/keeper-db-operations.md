# Keeper DB Operations — работа с БД Бизнес-Машины

Подключение к PostgreSQL `business_machine` через SSH-туннель к хосту 91.132.57.16 → Docker exec в контейнер `acetennis-hasura_acetennis-postgres`. Все детали и подводные камни — в `references/keeper-db-operations-pitfalls.md`.

## Принцип: schema-first

**Всегда начинай с `\d <table>` перед любым SELECT/INSERT/UPDATE.** Имена колонок в SOUL.md и system prompt могут устареть. Реальность — только в `\d`.

## Подключение

Конфиг: `/opt/data/profiles/shared/db_config.sh`

```bash
source /opt/data/profiles/shared/db_config.sh
# DB_HOST=91.132.57.16, DB_USER=root, DB_NAME=business_machine
# PG_CONTAINER_PATTERN=acetennis-hasura_acetennis-postgres
```

### Быстрый запрос
```bash
source /opt/data/profiles/shared/db_config.sh && db_query "SELECT ..."
```

### Сырой запрос (отладка)
```bash
source /opt/data/profiles/shared/db_config.sh
container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")
sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker exec $container psql -U postgres -d $DB_NAME -c 'SQL ЗДЕСЬ'"
```

### Дамп базы (pg_dump — только raw sshpass)
```bash
source /opt/data/profiles/shared/db_config.sh
container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")
sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker exec $container pg_dump -U postgres -d $DB_NAME --no-owner --no-acl" \
  > /path/to/dump.sql
```

## Основные таблицы

Полная схема всех таблиц — в `references/keeper-db-full-schema.md`.

### agent_events — очередь событий
```
Column       | Type
id           | integer (PK)
agent_id     | integer, nullable
project_id   | integer, nullable
event_type   | text, NOT NULL
payload      | jsonb, nullable
created_at   | timestamptz
processed    | boolean
```

### metrics — метрики проектов
### projects — проекты
### skills_registry — Шкаф навыков

## Рабочий процесс обработки очереди событий

1. schema-first: `\d agent_events`
2. Забрать необработанные: `SELECT ... FROM agent_events WHERE processed = false ORDER BY created_at ASC`
3. Обработать каждое событие
4. Пометить обработанными: `UPDATE agent_events SET processed = true WHERE id IN (...)`
5. Если 0 событий → [SILENT]

## Подводные камни (быстрый список)

| Проблема | Решение |
|----------|---------|
| `db_query()` глушит stderr | Для отладки — только сырой sshpass |
| Контейнер меняет имя при редеплое | Всегда `docker ps --filter` |
| Многовыраженческий SQL через heredoc молча падает | По одному statement за вызов |
| `db_query()` молча падает (stdout пуст, exit 1) | raw sshpass + ssh |
| `execute_code` заблокирован в cron | Писать скрипт через write_file, запускать terminal() |
| Прямой psycopg2.connect не работает | Порт 5432 не опубликован, только через docker exec |
| pg_dump через `db_query()` не работает | Использовать raw sshpass |

Полный разбор: `references/keeper-db-operations-pitfalls.md`.
