# Анализ архитектуры сервера и мультиагентной системы
**Дата:** 22.06.2026  
**Контекст:** После апгрейда RAM до 3.8 GB и исследования всех процессов

## Текущее состояние сервера

**Хост:** 3.8 GB RAM, 2 CPU (AMD EPYC 9654), 79 GB диск (54 GB занято, 72%)
**Swap:** 4 GB (почти не используется, ~8 MB)
**Доступно:** ~1.3 GB RAM

### Потребители RAM (топ-20)

| № | Процесс | RAM | Можно отключить? |
|---|---------|:---:|------------------|
| 1 | Hermes gateway (я) | 382 MB | НЕТ — ядро |
| 2 | MySQL (stairs-mysql) | 358 MB | НЕТ — CRM Лестниц |
| 3 | Hasura GraphQL (acetennis) | 172 MB | ДА — теннис не активен |
| 4 | bash-language-server | 145 MB | ДА — дубль LSP |
| 5 | Pyright (langserver) | 141 MB | ДА — дубль LSP |
| 6 | MariaDB (acetennis) | 120 MB | ДА — вторая БД |
| 7 | systemd-journald | 104 MB | НЕТ — системный |
| 8 | Dockerd | 99 MB | НЕТ — обязателен |
| 9 | php-fpm ×2 | 71+71 MB | НЕТ — CRM Лестниц |
| 10 | Yonote MCP | 66 MB | НЕТ — документация |
| 11 | next-server (acetennis frontend) | 62 MB | ДА |
| 12 | node dist/main (acetennis backend) | 60 MB | ДА |
| 13 | @AndreStair listener | 42 MB | НЕТ — клиенты |
| 14 | PostgreSQL (acetennis) | 28 MB | ДА — третья БД |
| 15 | serve -s build | 29 MB | ДА |
| 16 | yarn.js + npm (acetennis) | 69 MB | ДА |
| 17 | Vault server | 21 MB | НЕТ — безопасность |
| 18 | Caddy | 23 MB | НЕТ — reverse proxy |
| 19 | @AndreStair reactor | 13 MB | НЕТ — клиенты |
| 20 | Docker инфраструктура | ~50 MB | НЕТ |

### Acetennis — полный состав (6 контейнеров, 540 MB)

| Компонент | RAM |
|-----------|:---:|
| Hasura GraphQL | 172 MB |
| MariaDB | 120 MB |
| PostgreSQL | 28 MB |
| next-server (frontend) | 62 MB |
| node dist/main (backend) | 60 MB |
| serve + yarn + npm | ~100 MB |

### Docker контейнеры (все без лимита)

| Контейнер | Статус | Нужен? |
|-----------|--------|:------:|
| hermes-gateway | Up | ✅ |
| hermes | Restarting | ❌ дубль |
| stairs-frontend | Up | ✅ CRM Лестниц |
| stairs-php | Up | ✅ CRM Лестниц |
| stairs-mysql | Up | ✅ CRM Лестниц |
| acetennis-app | Up | ❌ теннис |
| acetennis-backend | Up | ❌ теннис |
| acetennis-redis | Up | ❌ теннис |
| acetennis-frontend | Up | ❌ теннис |
| acetennis-hasura | Up | ❌ теннис |
| acetennis-postgres | Up | ❌ теннис |

## Плановая мультиагентная архитектура (по plan-vnedreniya-v4.txt)

### 5 агентов (план) + эволюция

| Агент | Тип | RAM | Статус |
|-------|-----|:---:|:------:|
| 🤖 Гермес (:8642) | gateway постоянный | 400 MB | ✅ работает |
| 👨‍💻 Главный Программист (:8643) | gateway постоянный | 250 MB | 🟡 профиль есть |
| 🎨 Дизайнер (:8644) | gateway постоянный | 200 MB | 🟡 профиль есть |
| ✍️ Копирайтер (:8645) | gateway постоянный | 200 MB | 🟡 профиль есть |
| 🔍 Скаут | по запросу / cron | 0 | 🟡 cron работает |
| 📜 Хранитель | cron | 0 | 🟡 cron работает |
| 🔑 Мастер Ключей | cron | 0 | 🟡 cron работает |
| 🧠 RLM | по запросу (delegate_task) | ~200 MB при запуске | ⚪ не внедрён |
| 🧠 Cloud Code | инструмент для Программиста | ~200 MB при запуске | ⚪ установлен |
| ✏️ FreeBuff | ❌ упразднить | — | ❌ не нужен |

### Коммуникация: один бот @GermesMCP_bot

Все агенты отчитываются через Гермеса. Формат:
```
[эмодзи] [ИМЯ] · [статус]
[содержание]

Статусы: 🟢 OK, 🟡 В РАБОТЕ, 🔴 ОШИБКА, ⚪ ИНФО
```

### Правила вызова RLM

4 сценария (из team-protocol.md):
1. **Аудит** — проверка плана/ТЗ на слепые пятна
2. **Планирование** — построить план с нуля для новой задачи
3. **Контрольная точка** — при сбое проверить валидность оставшегося плана
4. **Ветвление** — при тупике перестроить дерево решений

4 автотриггера:
1. Логический тупик (2 пустых результата) → Планирование
2. Конфликт зависимостей → Аудит
3. Смена формата данных → Аудит
4. Критический сбой ключа → Аудит

### Оценка RAM для параллельной работы

**На 3.8 GB (текущий):**
- Обязательные сервисы: ~1.3 GB
- 4 gateway (Гермес + Программист + Дизайнер + Копирайтер): ~1.05 GB
- Системные накладные: ~0.5 GB
- **Итого:** ~2.85 GB → **запас ~0.95 GB**
- RLM и Cloud Code — по запросу, с проверкой что свободно >200 MB

**На 8 GB (если апгрейд применится):**
- Всё выше + Acetennis (0.5 GB) + увеличенные кэши (0.5 GB) + запас 3+ GB

### Что упразднить

- FreeBuff — не нужен, Cloud Code покрывает
- RLM-analyst профиль — RLM это инструмент, не агент
- Supergroup профиль — второй бот не нужен
- Hermes-дубликат контейнер — удалить
- LSP-серверы (bash + pyright) — убить

### Ключевые документы

- GOAL.md — /opt/data/GOAL.md (генеральная цель)
- plan-vnedreniya-v4.txt — /opt/data/office-design/plan-vnedreniya-v4.txt (план внедрения)
- team-protocol.md — /opt/data/office-design/team-protocol.md (протокол команды + RLM)
- tz-business-machine.md — /opt/data/office-design/tz-business-machine.md (ТЗ)
