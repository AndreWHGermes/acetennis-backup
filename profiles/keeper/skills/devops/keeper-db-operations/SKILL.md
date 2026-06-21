---
name: keeper-db-operations
description: Query and manage the Business Machine PostgreSQL database — the Keeper's source of truth for agent_events, metrics, projects, and skills_registry.
category: devops
triggers:
  - "SELECT|INSERT|UPDATE.*agent_events|metrics|projects|skills_registry"
  - "подключись к БД|запрос.*business_machine|psql.*business_machine"
  - "непроцессированные события|очередь событий|processed.*false"
  - "якорь|anchor.*event|Свод правил"
  - "weekly review|еженедельный отчёт|метрики проекта"
  - "зафиксируй в летопись|обнови метрики"
---

# Подключение к БД Бизнес-Машины

База данных PostgreSQL (`business_machine`) находится на хосте `91.132.57.16` внутри Docker-контейнера в Docker Swarm. Прямого TCP-подключения нет — все запросы идут через SSH → `docker exec`.

## Конфиг

Всегда сначала загружай конфиг:

```bash
source /opt/data/profiles/shared/db_config.sh
```

Переменные конфига:
| Переменная             | Значение                                  |
|------------------------|-------------------------------------------|
| `DB_HOST`              | `91.132.57.16`                            |
| `DB_USER`              | `root` (SSH-пользователь)                 |
| `DB_PASS`              | `@ceTenn1s`                               |
| `DB_NAME`              | `business_machine`                        |
| `PG_CONTAINER_PATTERN` | `acetennis-hasura_acetennis-postgres`     |

**Важно**: пользователь PostgreSQL внутри контейнера — `postgres` (не `root`).

## Два способа выполнения запросов

### Способ 1: функция `db_query()` (рекомендуемый)

```bash
source /opt/data/profiles/shared/db_config.sh
db_query "SELECT id, event_type FROM agent_events WHERE processed = false;"
```

Функция сама находит контейнер и выполняет запрос. **НО**: если контейнер пересоздавался (Swarm меняет суффикс), функция может не найти его с первой попытки — тогда делай вручную (способ 2).

### Способ 2: ручной двухшаговый (надёжнее)

Шаг 1 — найти актуальное имя контейнера:
```bash
sshpass -p '@ceTenn1s' ssh -o StrictHostKeyChecking=no root@91.132.57.16 \
  "docker ps --filter name=acetennis-hasura_acetennis-postgres --format '{{.Names}}'"
```

Шаг 2 — выполнить запрос, подставив имя контейнера:
```bash
CONTAINER="acetennis-hasura_acetennis-postgres.1.xxxxx"  # из шага 1
sshpass -p '@ceTenn1s' ssh -o StrictHostKeyChecking=no root@91.132.57.16 \
  "docker exec $CONTAINER psql -U postgres -d business_machine -c 'SQL ЗАПРОС'"
```

## Схема ключевых таблиц

### agent_events — очередь событий агентов
| Колонка     | Тип        | Описание                           |
|-------------|------------|-------------------------------------|
| id          | integer    | Первичный ключ (serial)             |
| agent_id    | integer    | ID агента (FK)                      |
| project_id  | integer    | ID проекта (FK)                     |
| event_type  | text       | Тип события: 'anchor', 'log', etc. |
| payload     | jsonb      | Данные события                      |
| created_at  | timestamptz| Время создания                      |
| processed   | boolean    | Флаг обработки (default: false)     |

**Внимание**: в таблице нет колонки `agent_name` — вместо неё `agent_id` (integer). Для получения имени агента нужен JOIN с таблицей agents.

### metrics — летопись метрик
_(Уточнить схему при первой записи)_

### projects — проекты
_(Уточнить схему при первом обращении)_

### skills_registry — Шкаф навыков
_(Уточнить схему при первом обращении)_

## Обработка очереди событий (типовой workflow)

1. Забрать непроцессированные события:
   ```sql
   SELECT id, event_type, agent_id, project_id, payload, created_at
   FROM agent_events WHERE processed = false ORDER BY created_at;
   ```

2. Для каждого события:
   - Если `event_type = 'anchor'` — извлечь правило из `payload`, добавить в Свод правил
   - Записать метрики в таблицу `metrics`
   - Обновить метрики проекта в `projects`

3. Пометить обработанными:
   ```sql
   UPDATE agent_events SET processed = true WHERE id IN (...);
   ```

4. Если паттерн повторяется 3+ раза — создать запись в `skills_registry`

## Pitfalls

- **Динамическое имя контейнера**: Docker Swarm добавляет суффикс `.1.xxxxx` при каждом пересоздании. Нельзя хардкодить имя контейнера — всегда находи его через `docker ps --filter`.
- **SSH timeout**: соединение может рваться при долгом бездействии. Для запросов с большим объёмом данных используй `db_query_file()`.
- **Экранирование кавычек**: внутри `docker exec ... psql -c "..."` внешние двойные кавычки конфликтуют с SQL-строками. Используй одинарные кавычки для SQL и двойные для shell, либо `$$`-quoting в psql.
- **db_query() может молча упасть**: если контейнер не найден, функция возвращает `exit 1` с пустым выводом. При сбое переходи на ручной двухшаговый метод.
- **Нет колонки agent_name**: в agent_events только agent_id (integer). Не используй `agent_name` в запросах.
- **Пароль в открытом виде**: пароль `@ceTenn1s` передаётся через sshpass. Не логируй вывод команд с паролем.
