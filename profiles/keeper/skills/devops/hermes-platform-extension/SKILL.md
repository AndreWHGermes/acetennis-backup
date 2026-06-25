---
name: hermes-platform-extension
description: "Extend Hermes Agent with new business capabilities without modifying core code — use JSON state files, profiles, cron, and Kanban. Covers state schema design, structured manifests, and safe migration patterns."
category: devops
---

# Hermes Platform Extension

Добавление новых возможностей в Hermes Agent без установки нового ПО и без перестройки ядра.

## Принципы

- Использовать существующие механизмы Hermes: профили, Kanban, cron, бэкапы
- Новые сущности хранить в JSON-файлах в `~/.hermes/state/`
- Новые профили создавать по аналогии с существующими
- Не трогать работающее ядро (no core modification)

## Структура манифеста миграции

Любые крупные изменения проводить через структурированный манифест:

```markdown
# MIGRATION MANIFEST v2.0

## ЦЕЛЬ
Краткое описание новых возможностей.

## ПРИНЦИПЫ
Правила расширения без изменения ядра.

## ПОРЯДОК ШАГОВ

### ШАГ 0: Бэкап текущего состояния
- Проверить, что cron-бэкапы работают
- Создать pre-migration backup (см. hermes-backup skill → pre-migration backup)
- Подтвердить точку возврата

### ШАГ 1: Создание файлов состояния
- Создать `~/.hermes/state/` с JSON-файлами для новых сущностей
- Каждый файл: schema_version, created_at, last_updated, метаданные
- Стартовать с пустыми коллекциями (projects: {}, events: [], ...)

### ШАГ 2: Создание профилей
- Создать профили по аналогии с существующими
- Каждый профиль получает свою директорию в `~/profiles/`
- Назначить профили cron-задачам

### ШАГ 3: Cron-задачи и Event Loop
- Создать cron-задачи для периодической обработки
- Использовать профили для изоляции контекста
- Добавить мониторинг через существующий watchdog

### ШАГ 4: Интеграция с Kanban
- Добавить задачи в Kanban для HITL (Human In The Loop)
- Использовать существующие Kanban-механизмы

### ШАГ 5: Мониторинг и метрики
- Health Score, Velocity Score — вычислять через cron
- Сохранять в state/project_state.json
- Алерты через Telegram

## Справочная структура state-файлов

### project_state.json
```json
{
  "projects": {
    "<project_id>": {
      "name": "string",
      "current_phase": "research|planning|development|testing|deployment|operation",
      "current_owner": "agent|human",
      "next_action": "string",
      "risk_level": "low|medium|high|critical",
      "health_score": 0,
      "velocity_score": 0,
      "last_assessment": "ISO timestamp",
      "metadata": {}
    }
  },
  "_schema_version": "2.0",
  "_created_at": "ISO timestamp",
  "_last_updated": null
}
```

## Диагностика перед началом миграции

Перед любыми изменениями проверить:

```bash
ls -la /opt/data/backups/          # есть ли бэкапы
ls -la /opt/data/state/            # уже есть state-файлы? (2>/dev/null)
ls /opt/data/cron/jobs.json        # cron-задачи
python3 -c "import json; d=json.load(open('/opt/data/cron/jobs.json')); [print(j['id'][:8]+': '+j.get('name','unnamed')+' - '+j.get('schedule','?')) for j in d.get('jobs',[])]"
ls /opt/data/profiles/              # существующие профили
file /opt/data/kanban.db            # Kanban
```

## Pitfalls

- **Cross-profile skills**: skills created while a profile is active (e.g. `keeper`) may not be visible from other profiles (e.g. `default`). Always verify with `skills_list()` after creation. If the skill isn't visible, re-create it from the target profile or use `external_dirs` in config.yaml.
- **State directory doesn't exist by default**: must be created (`mkdir -p ~/.hermes/state/`) before writing any state files.
- **Cron jobs.json uses per-job UUIDs**: never hardcode job IDs — always use `cronjob action='list'` to discover them.
- **Pre-migration backup must happen BEFORE any writes**: if you write state files first, then back up, the backup already contains partial migration state.
