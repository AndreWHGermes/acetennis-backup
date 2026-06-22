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

**⚠️ Перед любыми действиями: загрузи этот навык!** Без него ты потратишь 3-4 хода на попытки прямого TCP-подключения, голого SSH и `execute_code` — все они обречены на провал в окружении Бизнес-Машины. Загрузка навыка первым ходом экономит время.

1. schema-first: `\d agent_events`
2. Забрать необработанные с JOIN-ами для человекочитаемых имён:

```sql
SELECT e.id, e.event_type,
       a.name AS agent_name,
       p.name AS project_name,
       e.payload, e.created_at
FROM agent_events e
LEFT JOIN agents a ON e.agent_id = a.id
LEFT JOIN projects p ON e.project_id = p.id
WHERE e.processed = false
ORDER BY e.created_at ASC;
```

3. Обработать каждое событие:
   - `event_type = 'anchor'` → извлечь правило из payload, сохранить в `skills_registry` с `type='rule'` (отдельной таблицы `rules` нет — проверено `\d rules`)
   - Повторяющийся паттерн (3+ однотипных) → INSERT в `skills_registry` с `type='skill'`, `status='proposed'`
   - Все события → INSERT в таблицу `metrics` (project_id, metric_name, metric_value)
4. Пометить обработанными: `UPDATE agent_events SET processed = true WHERE id IN (...)`
5. Если 0 событий → [SILENT] (пустой ответ, доставка подавляется)

## Подводные камни (быстрый список)

| Проблема | Решение |
|----------|---------|
| `db_query()` глушит stderr | Для отладки — только сырой sshpass |
| Контейнер меняет имя при редеплое | Всегда `docker ps --filter` |
| Многовыраженческий SQL через heredoc молча падает | По одному statement за вызов |
| `db_query()` молча падает (stdout пуст, exit 1) | raw sshpass + ssh |
| Прямой TCP-psql (`psql -h 91.132.57.16`) — Connection refused | Порт 5432 не опубликован. Только sshpass + SSH + docker exec |
| Голый SSH без sshpass — Permission denied (publickey,password) | Всегда `sshpass -p "$DB_PASS"`. Голый `ssh root@91.132.57.16` не работает без ключа |
| Забыл как подключиться — agent тратит ходы на гадание | `session_search(query="keeper db sshpass")` — найти предыдущие успешные сессии с правильным паттерном |
| `execute_code` заблокирован в cron | Писать скрипт через write_file, запускать terminal() |
| Таблицы `rules` не существует | Якоря → `skills_registry` с `type='rule'`. Всегда `\d` перед INSERT |
| pg_dump через `db_query()` не работает | Использовать raw sshpass |

Полный разбор: `references/keeper-db-operations-pitfalls.md`.
