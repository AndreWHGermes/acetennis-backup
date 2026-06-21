---
name: daily-backup
description: "Daily GitHub + PostgreSQL backup for the Keeper agent. Covers selective git staging, pg_dump via SSH, and the backup report format."
version: 1.0.0
---

# Daily Backup — ежедневный бэкап Бизнес-Машины

Выполняется Хранителем ежедневно в 04:00 МСК.

## Что бэкапим

1. **Код и конфиги** → GitHub (`AndreWHGermes/acetennis-backup`, ветка master)
2. **База данных** → локальный SQL-дамп (`/opt/data/backups/business_machine_YYYY-MM-DD_HHMM.sql`)

---

## 1. GitHub: код и конфиги

### 1.1 Проверить состояние репозитория

```bash
cd /opt/data
git status --short
```

### 1.2 Селективное staging (НЕ `git add -A`!)

`git add -A` захватывает embedded git-репы (better-design, calculator_bot, cloud-code, taste-skill) и тонны кэшей (.cache/fontconfig, .claude/backups). Вместо этого:

```bash
# Только изменённые tracked-файлы
git add -u

# Плюс новые важные конфиги (выборочно)
git add config.yaml cron.d/ config.yaml 2>/dev/null
```

**Что НЕ добавлять:**
- Embedded git-репы (better-design, calculator_bot, cloud-code/repo, impeccable, taste-skill, chronicler, content-machine)
- `.cache/`, `.claude/projects/`, `.npm/`, `node_modules/`
- `cron/output/` (сгенерированные отчёты)
- `backups/` (предыдущие дампы)
- `chroma_db/`, `*.session`, `audio_cache/`
- Временные скрипты (`_test_ds.py`, `check_*.py`, `analyze_*.py`)
- `config.yaml.bak`, `config_backup.yaml` и прочие бэкапы конфигов
- HTML-мокапы (`crm-mockup-*.html`)

### 1.3 Закоммитить и запушить

```bash
TIMESTAMP=$(TZ=Europe/Moscow date '+%Y-%m-%d_%H:%M_MSK')
git commit -m "backup: Бизнес-Машина $TIMESTAMP — код и конфиги (без сессий и секретов)"
git push origin master
```

---

## 2. PostgreSQL: дамп business_machine

База живёт в Docker-контейнере на хосте 91.132.57.16. Прямого доступа к порту 5432 нет — только через `docker exec`.

### 2.1 Найти контейнер

```bash
source /opt/data/profiles/shared/db_config.sh
container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")
```

Имя контейнера динамическое (Docker Swarm добавляет суффикс), например: `acetennis-hasura_acetennis-postgres.1.u08xx07nobpqgto1jsl6zjjxv`.

### 2.2 Снять дамп

```bash
sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker exec $container pg_dump -U postgres -d $DB_NAME --no-owner --no-acl" \
  > /opt/data/backups/business_machine_$(TZ=Europe/Moscow date '+%Y-%m-%d_%H%M').sql
```

**Важно:** `db_query()` из db_config.sh **глушит stderr** и может молча провалиться. Для pg_dump всегда используй raw `sshpass` + `ssh`.

### 2.3 Проверить дамп

```bash
head -5 <dumpfile>   # Должно быть: "-- PostgreSQL database dump"
tail -5 <dumpfile>   # Должно быть: "-- PostgreSQL database dump complete"
ls -lh <dumpfile>    # Размер
```

---

## 3. Формат отчёта

После бэкапа вывести:

```
📜 Хранитель · Ежедневный бэкап — DD MMMMM YYYY, HH:MM МСК

### ✅ GitHub: код и конфиги
| Репозиторий | AndreWHGermes/acetennis-backup |
| Коммит | <sha> |
| Изменено файлов | N (+X / −Y строк) |

### ✅ PostgreSQL: дамп business_machine
| Файл | backups/business_machine_YYYY-MM-DD_HHMM.sql |
| Размер | X KB |
| Таблиц | N |
```

---

## Подводные камни

| Проблема | Решение |
|----------|---------|
| `git add -A` засасывает embedded git-репы и кэши | Только `git add -u` + выборочно новые конфиги |
| Embedded repo уже в staging | `git rm --cached -f <dirname>` |
| `db_query()` молча падает на pg_dump | Использовать raw `sshpass` + `ssh` напрямую |
| `execute_code` заблокирован в cron | Все команды через `terminal()` |
| Контейнер меняет имя при редеплое | Всегда `docker ps --filter` для поиска |
