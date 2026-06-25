# Migration Manifest Example: Hermes Native v2.0

Executed 2026-06-22 on Hermes Agent v0.15.1 (Docker container, server acetennis.ru)

## Context
Server had been restored from backup after upgrade. State files didn't exist, profiles had default SOUL.md, no HITL, no monitoring. Goal: add Opportunity Pipeline, HITL, monitoring, Event Sourcing without installing new software or modifying core Hermes code.

## Full Manifest (10 Steps)

### ШАГ 0: БЭКАП ТЕКУЩЕГО СОСТОЯНИЯ
```bash
mkdir -p /opt/data/pre_migration_backup_$(date +%Y%m%d_%H%M%S)
cp /opt/data/config.yaml $_/
cp /opt/data/state.db $_/ 2>/dev/null
cp -r /opt/data/profiles $_/profiles
cp -r /opt/data/secure-vault $_/
```

### ШАГ 1: СОЗДАНИЕ ФАЙЛОВ СОСТОЯНИЯ
```bash
mkdir -p /opt/data/state
# Create 5 JSON files (see state-file-schemas.md)
```

Files created:
- `state/project_state.json` — `{"projects": {}}`
- `state/opportunities.json` — `{"opportunities": []}`
- `state/agent_performance.json` — 8 agents with metrics
- `state/system_events.log` — `[]`
- `state/failed_tasks.json` — `{"failed": []}`

### ШАГ 2: СОЗДАНИЕ/ОБНОВЛЕНИЕ ПРОФИЛЕЙ АГЕНТОВ
Created 3 new profiles (critic, synthesizer, cto), updated 7 existing (scout, rlm-analyst, copywriter, designer, keeper, chief-programmer, master-keys). Each profile at `/opt/data/profiles/<name>/SOUL.md`.

### ШАГ 3: НАСТРОЙКА HITL (Telegram-кнопки)
Created `/opt/data/scripts/hitl_send.py`. Sends Telegram inline keyboard with ✅/❌ buttons when a Scout finds an update requiring approval.

### ШАГ 4: РАСШИРЕНИЕ INFRASTRUCTURE MONITOR
Created `/opt/data/scripts/infrastructure_monitor.sh` + cron `*/5 * * * *`. Checks: all profiles exist, all state files exist, state.db accessible, secure-vault present, recent backups.

### ШАГ 5: EVENT SOURCING
Created `/opt/data/scripts/log_event.sh`. Usage: `bash log_event.sh event_type entity_type entity_id '{"payload":"value"}'`.

### ШАГ 6: RECOVERY QUEUE
Created `/opt/data/scripts/recovery_worker.sh` + cron `*/5 * * * *`. Retries failed tasks up to 3 times, then marks as 'dead'.

### ШАГ 7: KANBAN
Extended Kanban columns: Proposed, Sandbox, Approved, Deployed.

### ШАГ 8: ТЕСТИРОВАНИЕ ПЕРВОГО КОНТУРА
Created test opportunity: "Найти 5 конкурентов для ниши X" with score 75. Updated agent_performance.json with scout/analyst metrics. Logged migration_start event.

### ШАГ 9: ФИНАЛЬНЫЙ ОТЧЁТ
```
✅ Миграция завершена. Система работает на новой архитектуре (Hermes Native).
- Все state-файлы созданы.
- Все профили созданы/обновлены.
- HITL настроен.
- Infrastructure Monitor расширен.
- Event Sourcing логируется.
- Recovery Queue настроена.
- Kanban обновлён.
- Тестовый контур пройден.
```

## Rollback Plan
If any step failed: stop, report error, restore from backup:
```bash
cp -r /opt/data_backup_pre_migration /opt/data
cp -r /opt/data/profiles_backup_pre_migration /opt/data/profiles
```

## Lessons Learned
1. **Always backup before migration** — even simple changes
2. **One step at a time** — confirm each step before next
3. **Test immediately** — after all steps, run a full test cycle
4. **Tag state files** — use `created_at` timestamps for audit
5. **Recovery queue** prevents silent task loss
