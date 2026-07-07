# Case Study: CRM для межэтажных лестниц — System Design Deep-Dive

**Дата:** 6 июля 2026  
**Метод:** 5-agent parallel design + Critic review + final spec → external feedback → 7-volume enterprise specification  
**Результат:** Полная enterprise-спецификация (7 томов), готовая к реализации  

---

## Фаза 1 — Batch design (4 агента параллельно)

Architect Agent + Chief Programmer + RLM Analyst + Scout получили полный бриф и анализировали одновременно.

**Ключевое открытие Scout:** ERPNext (Frappe Framework) — лучший кандидат (9/10). Адаптация 2-3 недели vs 5-8 недель писать с нуля.

## Фаза 2 — Синтез + Critic

После получения всех 4 отчётов → сводка. Пользователь сказал: «Запусти критика». Critic получил все 4 отчёта + синтез.

**Ключевые находки Critic:**
- Вилка стеков (PHP/FastAPI/ERPNext) — фатальная неопределённость
- 15 статусов → overengineering → 8
- Маскировка контактов → строгая (не открывать никогда)
- Telethon → только для топиков, все данные через Bot API
- Google Tables real-time → технически опасно → раз в час
- Backup + audit log — пропущены, критичны

## Фаза 3 — Переработка + финальная спецификация .md

Создан `/opt/data/builder/lesnitsy-crm-spec.md` (31 KB, 14 разделов) — самодостаточный документ.

## Фаза 4 — Внешний feedback (StairsOS 7-volume enterprise specification) — ⭐ НОВОЕ

Пользователь передал финальную спецификацию в стороннюю систему для получения обратной связи. Система вернула **полный enterprise-формат** в 7 томах:

| Том | Содержание | Источник |
|---|---|---|
| **Том 1-2** | Project Goals + Database (8 таблиц, UUID PK, leads→orders) | Внешняя система (StairsOS MVP) |
| **Том 3** | Backend Architecture — Clean Architecture + DDD-lite, 11 сервисов, Repository Layer | Внешняя система |
| **Том 4** | Telegram Subsystem — Inline Keyboard + FSM (никаких `/команд`), 6 ролей | Внешняя система |
| **Том 5** | Deployment & Infrastructure — Docker Compose, DR ≤ 30 мин, bootstrap, Fail2Ban | Внешняя система |
| **Том 6** | Testing & QA — 5 уровней, 6 E2E сценариев, CI gate, 90% coverage | Внешняя система |
| **Том 7** | API & OpenAPI — 30+ endpoints, callback data, каталог ошибок (составлен мной) | Синтезирован мной |

### Ключевые изменения, внесённые внешней системой:

| Аспект | Было в нашей спецификации | Стало после StairsOS | Почему |
|---|---|---|---|
| **Стек** | ERPNext (готовый) | **FastAPI + SQLAlchemy + APScheduler + MinIO** | ERPNext — тяжёлый оверхэд для 5 пользователей |
| **Архитектура** | CRUD-стиль | **DDD-lite: модули вокруг доменов** | Гибкость для будущих изменений |
| **Telegram** | `/команды` (slash) | **Inline Keyboard + FSM-диалоги** | Удобнее для нетехнических пользователей |
| **Роли** | 5 (админ, партнёр, замерщик, исполнитель, бухгалтер) | **6 (админ, менеджер, замерщик, производство, монтаж, партнёр)** | Разделение производства и монтажа |
| **PK** | SERIAL (INT) | **UUID** | Распределённая система |
| **Файлы** | Локальный диск | **MinIO** | S3-совместимое, масштабируемое |
| **Очереди** | Celery | **APScheduler + Redis очереди** | Проще, меньше зависимостей |
| **Требования к серверу** | Не указаны | **4 CPU / 8 GB RAM / 100 GB SSD / Ubuntu 24.04** | Минимальные требования |
| **DR (Disaster Recovery)** | pg_dump только | **RTO ≤ 30 мин, 8 шагов, bootstrap** | Формализованный процесс |
| **Тесты** | Не описаны | **5 уровней, CI gate, 90% coverage** | Enterprise-стандарт |
| **Том 7 (API)** | Не было | **30+ endpoints, callback data, 18 кодов ошибок** | Составлен мной по логике всех томов |

### Структура enterprise-спецификации (шаблон для будущих проектов)

Каждый том следует единому формату:
1. **Назначение** — зачем этот том
2. **Архитектура** — компоненты и связи
3. **Спецификация** — детальное описание
4. **Definition of Done** — чек-лист готовности
5. **Architectural notes** — что добавить сверх базы

## Ключевые решения (финальные)

| Решение | Значение |
|---|---|
| Стек | FastAPI + PostgreSQL 16 + Redis + APScheduler + MinIO + aiogram 3 |
| Архитектура | Clean Architecture + DDD-lite, Router→Controller→Service→Repository |
| Telegram | Inline Keyboard + FSM, только кнопки, никаких `/команд` |
| Роли | 6: админ, менеджер, замерщик, производство, монтаж, партнёр |
| Статусы | 7: NEW→MEASUREMENT→CALCULATION→APPROVED→PRODUCTION→INSTALLATION→CLOSED |
| Маскировка | Строгая — контакты не открываются никогда |
| Backup | pg_dump ежедневно, DR ≤ 30 мин |
| Audit | event_log — каждое действие |
| Hermes | Строит и уходит, система автономна |
| Сроки | 4-5 недель (1 разработчик) |

## Использованные навыки

1. `multi-agent-system` — полный deep-dive pipeline (4+1 агент)
2. `rag-memory` — поиск контекста по RAG
3. Принцип «бери уже готовые компоненты» — Scout искал open-source CRM
4. **External feedback loop** — spec → внешняя система → 7 томов → синтез → реализация
