---
name: daily-backup
description: Daily GitHub + PostgreSQL backup for the Keeper agent. Commit-push all Hermes configs/skills/profiles to GitHub, then dump the business_machine database.
tags: [backup, cron, git, postgresql, keeper]
---

# Daily Backup — ежедневный бэкап Бизнес-Машины

Двухэтапная процедура: (1) код и конфиги на GitHub, (2) дамп PostgreSQL.

## Шаг 1 — GitHub: код и конфиги

Репозиторий: `AndreWHGermes/acetennis-backup` (ветка `master`).

```bash
cd /opt/data
git add -u                          # только изменённые tracked-файлы
git add config.yaml cron/jobs.json memories/ profiles/ skills/ .hermes/
```

**НЕ добавлять** вложенные git-репозитории (`better-design/`, `calculator_bot/` и т.п.) — они не должны попадать в коммит.

### Коммит и пуш

```bash
git commit -m "📜 Daily backup $(date +%Y-%m-%d) — skills, configs, profiles, cron"
git push origin HEAD
```

### Подводный камень: GitHub Push Protection

GitHub автоматически сканирует коммиты на наличие секретов (API-ключи, токены). Если пуш отклонён с ошибкой `GH013: Repository rule violations`:

1. Найти файлы с секретами (GitHub указывает путь и строку в ошибке):
   ```bash
   grep -rn 'sk-[a-zA-Z0-9]\{20,\}' profiles/ --include='*.md'
   ```

2. Удалить файлы из индекса и исправить коммит:
   ```bash
   git rm --cached path/to/secret-file.md
   git commit --amend --no-edit
   git push origin HEAD
   ```

3. **Файлы останутся на диске**, но не попадут в GitHub. После пуша убедись, что секреты в этих файлах замаскированы или вынесены в переменные окружения.

### Профилактика секретов перед пушем

```bash
git diff --cached --name-only | xargs grep -lE '(sk-[a-zA-Z0-9]{20,}|ghp_[a-zA-Z0-9]{20,}|xai-[a-zA-Z0-9]{20,})'
```

Если вывод не пуст — разберись с этими файлами ДО пуша.

## Шаг 2 — PostgreSQL: дамп business_machine

Используется процедура из навыка `keeper-db-operations` (раздел «Дамп базы»).

```bash
source /opt/data/profiles/shared/db_config.sh
BACKUP_DIR="/opt/data/profiles/keeper/backups"
mkdir -p "$BACKUP_DIR"
DUMP_FILE="$BACKUP_DIR/business_machine_$(date +%Y-%m-%d).sql"

container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")

sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker exec $container pg_dump -U postgres -d $DB_NAME --no-owner --no-acl" \
  > "$DUMP_FILE"
```

## Шаг 3 — Отчёт

После обоих шагов вывести краткую сводку:

| Что | Детали |
|-----|--------|
| GitHub | Репозиторий, коммит, число изменённых файлов, исключённые файлы (если были) |
| PostgreSQL | Путь к дампу, размер, число строк, статистика таблиц (events/projects/skills/metrics) |

Для статистики:
```bash
source /opt/data/profiles/shared/db_config.sh && db_query "
  SELECT 'events' as tbl, count(*) FROM agent_events
  UNION ALL SELECT 'projects', count(*) FROM projects
  UNION ALL SELECT 'skills', count(*) FROM skills_registry
  UNION ALL SELECT 'metrics', count(*) FROM metrics;
"
```

## Зависимости

- `keeper-db-operations` — детали подключения к БД, pg_dump, подводные камни
- Конфиг: `/opt/data/profiles/shared/db_config.sh`
- `sshpass` должен быть установлен
