---
name: scout-daily-monitoring
description: Протокол ежедневного мониторинга Скаута — поиск новинок на GitHub, проверка релизов, сверка со Шкафом, формат доклада.
version: 1.0.0
triggers:
  - cron (раз в сутки)
  - запрос «найди решение для X» от Гермеса или Главного Программиста
  - триггер: новый релиз DeepSeek / Hermes / Claude
---

# 🔍 Скаут — Ежедневный мониторинг

Полный протокол автономного поиска новинок. Три режима: по запросу, по расписанию (cron), по триггеру.

## 1. Подготовка: запрос к Шкафу

Перед любым поиском — узнать что уже есть в `skills_registry`.

### Доступ к БД

БД PostgreSQL на удалённом хосте, доступ через SSH + Docker:

```bash
source /opt/data/profiles/shared/db_config.sh
container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")
sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" "docker exec $container psql -U postgres -d $DB_NAME -c '...'"
```

Схема `skills_registry`: `id, name, type, status, agent_id, prompt_ref, metrics_ref, created_at, updated_at`.
**Нет колонок** `category`, `version`, `source_url` — не пытаться SELECT по ним.

Детали подключения: [references/db-access-pattern.md](references/db-access-pattern.md).

## 2. Поиск на GitHub

### Учёт безопасности в cron-режиме

В cron-режиме **заблокированы**:
- `execute_code` — Python-скрипты с вызовом инструментов
- `python3 -c` — исполнение кода через флаг `-c`
- Пайпы `curl | python3` — триггерят security scan

**Рабочий паттерн**: сохранить curl в файл, читать через `read_file`.

```bash
# ✅ РАБОТАЕТ
curl -s "https://api.github.com/search/repositories?q=..." -o /tmp/result.json
read_file /tmp/result.json

# ❌ НЕ РАБОТАЕТ в cron
curl ... | python3 -c "..."            # security scan block
python3 -c "import json; ..."           # -c flag block
execute_code(...)                       # cron mode block
```

### Поисковые запросы (стандартный набор)

| Тема | Запрос | Период |
|------|--------|--------|
| AI-агенты | `ai agent autonomous tools created:>YYYY-MM-DD` | 7 дней |
| Multi-agent | `multi-agent framework orchestration created:>YYYY-MM-DD` | 14 дней |
| Hermes-specific | `hermes agent mcp autonomous created:>YYYY-MM-DD` | 30 дней |
| ACP ecosystem | `agent client protocol acp created:>YYYY-MM-DD` | 30 дней |

### Аутентификация

GitHub токен: `/opt/data/profiles/shared/.github_token_gh02` (может отсутствовать).
Без токена — unauthenticated API (60 запросов/час, достаточно).

```bash
# Без токена (основной режим)
curl -s "https://api.github.com/search/repositories?q=..." -o /tmp/result.json
```

## 3. Проверка релизов ключевых проектов

```bash
curl -sL "https://api.github.com/repos/NousResearch/hermes-agent/releases?per_page=5" -o /tmp/hermes_rel.json
curl -sL "https://api.github.com/repos/deepseek-ai/DeepSeek-V3/releases?per_page=5" -o /tmp/ds_rel.json
curl -sL "https://api.github.com/repos/anthropics/anthropic-sdk-python/releases?per_page=5" -o /tmp/anth_rel.json
```

JSON инспектировать через `read_file` (не python3 -c).

## 4. Сверка со Шкафом и фильтрация

1. `SELECT id, name, type, status FROM skills_registry ORDER BY id DESC`
2. Для каждой находки: есть ли уже в реестре?
3. Фильтр по значимости:
   - 🔴 **Критическое** — новый релиз Hermes, фреймворк >1000⭐
   - 🟡 **Значимое** — инструмент >100⭐, релевантный архитектуре
   - 🟢 **Информационное** — референс-ресурсы, curated lists
   - ⚪ **Пропустить** — <10⭐, нерелевантный домен, минорные SDK

## 5. Формат доклада

```
🔍 Скаут · 🟢 OK — Ежедневный мониторинг · ДД МММ ГГГГ

## 📊 Сводка: Шкаф (skills_registry)
[список]

## 🔴 НАЙДЕНО — КРИТИЧЕСКОЕ
### N. [Название] — [метрика]
- **Вышел**: [дата]
- **Что это**: [описание]
- **В Шкафу**: ❌/✅
- **Предлагаю**: [действие]

## 🟡 / 🟢 / ⚪ ...

## 🎯 ИТОГО: N находок
| Приоритет | Находка | Действие |
```

## 6. Триггеры

При сигнале «вышел новый DeepSeek/Hermes/Claude»:
1. Немедленный API-запрос релизов
2. Сравнение с последней известной версией в Шкафу
3. Если новее → доклад; если нет → молча

## 7. Критерии [SILENT]

Если за сутки нет находок уровня 🔴/🟡 → ответ `[SILENT]` (экономия бюджета).

## Важно

- Перед поиском консультироваться с Хранителем (если доступен)
- Не предлагать то, что уже в Шкафу
- Оценивать «как МЫ можем применить», а не «это круто»
- Для сложных находок — RLM Сценарий 1 (аудит применимости) из `rlm-integration`
