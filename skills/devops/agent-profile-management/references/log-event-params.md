# log_event.sh Parameter Reference

Standardized $1-$4 parameters for `log_event.sh` calls across all Hermes agent profiles.

## Parameter Format

```
bash /opt/data/scripts/log_event.sh <event_type> <entity_type> <entity_id> <json_data>
```

| Param | Purpose | Example |
|-------|---------|---------|
| $1 | Тип события | `TASK_STARTED`, `TASK_COMPLETED` |
| $2 | Тип сущности | `project`, `task`, `opportunity` |
| $3 | ID сущности | UUID, slug, или task ID |
| $4 | JSON-данные | `'{"key":"value"}'` |

## Per-Agent Event & Entity Types

### Keeper (Хранитель)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `BACKUP_STARTED` | `project` | Начало ежедневного бэкапа |
| `BACKUP_COMPLETED` | `project` | Бэкап выполнен |
| `WEEKLY_REVIEW` | `project` | Weekly Review проведён |
| `METRICS_UPDATED` | `system` | Обновление agent_performance.json |

### Scout (Скаут)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `SCAN_STARTED` | `project` | Начало поиска |
| `OPPORTUNITY_CREATED` | `opportunity` | Новая возможность найдена и записана |
| `OPPORTUNITY_SUBMITTED` | `opportunity` | Отправлено на HITL |
| `ANALYSIS_COMPLETED` | `analysis` | Анализ найденного решения завершён |

### CTO (Технический Архитектор)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `TASK_STARTED` | `task` | Начало работы над задачей |
| `TASK_COMPLETED` | `task` | Задача выполнена |
| `DESIGN_COMPLETED` | `project` | Архитектура спроектирована |
| `REVIEW_STARTED` | `code` | Начало code review |
| `REVIEW_COMPLETED` | `code` | Code review завершён |

### RLM Analyst (Аналитик)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `ANALYSIS_DONE` | `analysis` | Анализ завершён |
| `OPPORTUNITY_REVIEWED` | `opportunity` | Risk Score оценён, статус изменён |
| `METRICS_UPDATED` | `project` | Юнит-экономика пересчитана |

### Synthesizer (Синтезатор)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `SYNTHESIS_DONE` | `review` | Мнения критиков синтезированы |

### Critic (Критик)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `REVIEW_DONE` | `design` | Дизайн оценён |
| `REVIEW_DONE` | `code` | Код оценён |
| `REVIEW_DONE` | `task` | Задача оценена |

### Designer (Дизайнер)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `DESIGN_CREATED` | `design` | Дизайн-концепция создана |
| `DESIGN_REVIEWED` | `design` | Дизайн проверен |

### Copywriter (Копирайтер)
| Event Type | Entity Type | When |
|------------|-------------|------|
| `TEXT_CREATED` | `article` | Статья написана |
| `TEXT_CREATED` | `landing` | Лендинг написан |
| `PUBLISHED` | `article` | Текст опубликован |

## Master-Keys Exception

**DO NOT add log_event.sh to master-keys profile.** It manages secrets and must leave no trace.

## Testing

After updating a profile, test with:
```bash
bash /opt/data/scripts/log_event.sh TEST_EVENT system test '{"message":"test verification"}'
tail -3 /opt/data/state/system_events.log
```

Expected: the test entry appears in the log.
