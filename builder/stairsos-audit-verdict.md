# 🏛️ StairsOS MVP — Полный аудит пакета документов

**Дата:** 6 июля 2026  
**Аудитор:** Hermes Agent (Critic, Quality Gate Level 2)  
**Проверено:** 10 файлов, ~2500 строк  

---

## 1. ПОЛНОТА — 78%

### ✅ Что покрыто хорошо
- Бизнес-логика, роли, жизненный цикл, финансовая модель — развёрнуто
- Backend архитектура (Clean Architecture, сервисы, репозитории)
- Telegram-инфраструктура (супергруппы, топики, FSM, callback data)
- Развёртывание (Docker Compose, 6 контейнеров, backup, disaster recovery)
- API (30+ эндпоинтов, форматы ответов, схемы Pydantic, ошибки, rate limiting)
- Тестирование (5 уровней, smoke, performance, CI gate)
- CRM Research (8 систем, 9/10 ERPNext recommendation)
- RLM-анализ (7 конкурентов, 11 блоков рисков)

### ❌ Белые пятна и пропуски

| # | Пробел | Описание |
|---|--------|----------|
| 1 | **Таблица `orders` не определена** | `installations` и `contractor_accounting` ссылаются на `orders(id)`, но в схеме БД (секция 5) таблицы `orders` нет. Есть только `leads`. Непонятно, lead превращается в order и на каком статусе |
| 2 | **Lead→Order transition** | В жизненном цикле (10 статусов) нет точки, где lead становится order. API spec разделяет `/api/v1/leads` и `/api/v1/orders`, но в основном spec этой границы нет |
| 3 | **10% платежа** | 70% предоплата + 20% финальная = 90%. Куда делись 10%? В RLM-анализе это отмечено, но не исправлено |
| 4 | **Возвраты / переделки** | Есть статусы `refused`, `frozen`, `transferred`, `rework`, но нет ни таблицы refunds, ни алгоритма распределения убытков |
| 5 | **НДС и налоги** | Финансовая модель не учитывает НДС, налоги исполнителей (ИП/самозанятые). Чистая прибыль без налогов |
| 6 | **Доп. работы** | Демонтаж, доставка, подъём на этаж — не учтены. Отдельная услуга или включена в стоимость? |
| 7 | **Onboarding / обучение** | Нет ни одной страницы/команды/инструкции в документах по онбордингу новых пользователей |
| 8 | **Мониторинг и алертинг** | Нет метрик uptime, нет системы оповещения при падении сервисов (кроме health check бота) |
| 9 | **Cors / CSRF** | Не описаны (хотя API stateless с JWT) |

---

## 2. ПРОТИВОРЕЧИЯ — 7 найденных

### 🔴 Критические (блокируют кодинг)

#### П1. Статус-машина: Основной spec vs API spec — РАЗНЫЕ

| | Основной spec (секция 4.1) | API spec (секция 6) |
|---|---|---|
| Статус 2 | `MANAGER_ASSIGNED` | `measurement_assigned` (нет MANAGER) |
| Статус 3 | `MEASUREMENT_SCHEDULED` | — |
| Статус 7 | `INSTALLATION_SCHEDULED` | — |
| Статус 8 | `INSTALLATION_DONE` | `installation` (один) |
| Доп. статусы | `refused`, `frozen`, `transferred`, `rework` | `cancelled`, `rework` |

**Вывод:** API spec реализует другую (урезанную, старую) версию статусов. Кодить по нему нельзя.

#### П2. Роль Замерщик (surveyor) vs Менеджер (выездной)

- **Основной spec:** Роль называется **Менеджер (выездной)**. Выполняет замеры. Отдельного «замерщика» нет.
- **API spec:** Роль `surveyor` (замерщик) — отдельная, с собственными эндпоинтами (`/api/v1/measurements`). Отдельно `manager` — тоже есть.
- **`telegram_mapping`:** хранит `role = 'surveyor'` (старое имя).
- **`users` table:** нет колонки `surveyor_id`.

**Вывод:** Три документа называют одну и ту же роль тремя разными именами. Непонятно, кто делает замеры — manager или surveyor.

#### П3. Веб-доступ Исполнителя — самопротиворечие

- **Таблица 7.1 (строка 388-390):** Исполнитель — ❌ Нет доступа к вебу. «Только Telegram».
- **Секция 7.3 (строка 410-436):** Полноценный «Веб-кабинет исполнителя» с дашбордом, диаграммами маржинальности, внутренней бухгалтерией.
- **Секция 12 (отложено, строка 678):** «Веб-кабинет для исполнителя — Ему нужен только Telegram. Веб — если сам попросит».

**Вывод:** Три противоречащих друг другу утверждения об одном и том же.

#### П4. ERPNext vs FastAPI — стратегическая вилка

- **Основной spec (секция 10.1, строка 546):** `# Бэкенд ERPNext (или FastAPI)` — неопределённость в Docker Compose.
- **Этап 1 (строка 616):** «Развернуть ERPNext в Docker (Frappe Bench)».
- **Итоговые сроки (строка 705):** «Инфраструктура (Docker + ERPNext + PostgreSQL + backup)».
- **Том 3 (Backend Architecture):** Чистый FastAPI + SQLAlchemy + Clean Architecture. Ни слова про ERPNext.
- **Том 5 (Deployment):** Чистый FastAPI стек. Ни слова про ERPNext.
- **Research report:** Рекомендует ERPNext с оценкой 9/10 и временем адаптации 2-3 недели.

**Вывод:** Основной spec всё ещё держит ERPNext как вариант, но Томы 3,5,7 построены на FastAPI. Это фатальная неопределённость архитектуры.

### 🟡 Значительные

#### П5. Названия статусов — snake_case vs UPPER_CASE
- Основной spec: `NEW`, `MANAGER_ASSIGNED`, `MEASUREMENT_SCHEDULED` (UPPER_CASE)
- API spec: `new`, `measurement_assigned`, `measurement_done` (snake_case)
- `finances` таблица: флаги `prepaid_70`, `final_payment_20` (snake_case)

#### П6. telegram_mapping.role — устаревшие значения
- Значения: `partner/surveyor/contractor/admin`
- Актуальные роли: admin, manager, contractor, partner
- **`surveyor`** в списке — это должно быть `manager` или отдельная роль.

#### П7. Структура секции 3.9 API spec — задвоение
- Номер 3.9 используется дважды: для «Contractor Accounting» и для «Documents»
- JSON-пример для `commission-rates` (3.12) на самом деле показывает finance income — перепутан

---

## 3. РИСКИ ПРИ РЕАЛИЗАЦИИ

| # | Риск | Уровень | Почему |
|---|------|---------|--------|
| R1 | **Статус-машина сломается на первой неделе** | 🔴 | API spec и main spec дают разный набор переходов. Если не унифицировать — баги в каждом втором изменении статуса |
| R2 | **Lead vs Order — дублирование данных** | 🔴 | Нет чёткой границы. Можно получить два набора таблиц с перекрёстными ссылками |
| R3 | **Telegram mapping рассинхронизируется** | 🔴 | При создании топика через Telethon нет транзакционной гарантии: топик создан, но mapping не записан — заявка «потеряна» |
| R4 | **Financial расчёты разъедутся** | 🔴 | `contractor_profit` вычисляется в двух местах (finances и contractor_accounting) — при изменении одного второе не обновится |
| R5 | **ERPNext ghost dependency** | 🟡 | Если кто-то начнёт ставить ERPNext по старой spec — получит другой стек и другую архитектуру |
| R6 | **Отсутствие orders table = ошибки миграции** | 🔴 | `installations` и `contractor_accounting` с REFERENCES orders(id) упадут при создании |
| R7 | **10% нал/безнал не учтены** | 🟡 | Клиент на месте может доплатить наличными — это никак не отражено |
| R8 | **Telethon — хрупкая зависимость** | 🟡 | Зависимость от личного аккаунта админа. При 2FA, смене номера или блокировке API — создание топиков перестанет работать |

---

## 4. УТОЧНЕНИЯ ПОЛЬЗОВАТЕЛЯ (stairsos-updates-20260706.md)

| Требование | Отражено? | Статус |
|------------|-----------|--------|
| Администратор, Менеджер, Исполнитель, Партнёр | ✅ | В основном spec — да |
| Один человек — разные учётки | ✅ | В основном spec — да |
| Монтаж — отдельная стадия | ✅ | В основном spec — INSTALLATION_SCHEDULED / INSTALLATION_DONE |
| 10 статусов | ⚠️ | В основном spec — да (10). В API spec — 8 (+2 терминальных = 10, но другие названия) |
| contractor_accounting | ✅ | Таблица есть, но REFERENCES orders(id) — а orders нет |
| installations | ✅ | Таблица есть, но REFERENCES orders(id) — а orders нет |
| Финансовая модель | ✅ | Формула верна во всех документах |
| users.roles — массив | ✅ | ALTER TABLE есть |
| users.telegram_ids — несколько TG ID | ❌ | В spec только `telegram_id VARCHAR(100) UNIQUE`. Непонятно, один TG ID на пользователя или массив |
| Веб-кабинет исполнителя | ⚠️ | Противоречие: в таблице 7.1 — нет доступа, в 7.3 — полный веб |

**Итог:** 9 из 11 требований отражены. 2 — с проблемами (telegram_ids и веб-кабинет).

---

## 5. БАЗА ДАННЫХ

### 5.1. Таблицы (что есть в spec vs что нужно)

| Таблица | В spec | Статус |
|---------|--------|--------|
| `partners` | ✅ Есть | OK |
| `contractors` | ✅ Есть | OK |
| `surveyors` | ✅ В диаграмме, но SQL не показан | ⚠️ Нужен DDL |
| `leads` | ✅ Есть | OK |
| `clients` | ✅ Есть | OK |
| `finances` | ✅ Есть, расширена | OK |
| `stages` | ✅ Есть, но SQL не показан | ⚠️ Нужен DDL |
| `documents` | ✅ Есть, но SQL не показан | ⚠️ Нужен DDL |
| `telegram_mapping` | ✅ Есть | OK |
| `users` | ✅ Есть, расширена | OK |
| `event_log` | ✅ Есть | OK |
| `price_list` | ✅ В диаграмме, SQL не показан | ⚠️ Нужен DDL |
| `installations` | ✅ Есть | ⚠️ REFERENCES orders(id) — orders нет |
| `contractor_accounting` | ✅ Есть | ⚠️ REFERENCES orders(id), users(id) — orders нет |
| **`orders`** | **❌ НЕТ** | 🔴 **Нужно создать** |
| `telegram_messages` | ✅ Упомянута в томе 4 | ⚠️ SQL не показан |

### 5.2. Связи

| Связь | Статус |
|-------|--------|
| `installations.order_id → orders.id` | 🔴 **orders не существует** |
| `contractor_accounting.order_id → orders.id` | 🔴 **orders не существует** |
| `installations.manager_id → users.id` | ✅ OK (если users.id UUID) |
| `telegram_mapping.lead_id → leads.id` | ✅ OK |
| `telegram_mapping.client_id → clients.id` | ✅ OK |
| `leads → clients` | ✅ OK (но FK не показан) |
| `finances → leads/orders` | ⚠️ Неясно, finances привязаны к leads или orders |

### 5.3. Пропущенные индексы

Из показанных индексов только на `telegram_mapping`. Для реальной работы понадобятся:

| Таблица | Нужный индекс |
|---------|--------------|
| `leads` | `status`, `manager_id`, `partner_id`, `created_at` |
| `finances` | `lead_id`/`order_id` |
| `stages` | `lead_id`/`order_id`, `status` |
| `documents` | `lead_id`/`order_id`, `document_type` |
| `event_log` | `entity_type`, `entity_id`, `user_id`, `created_at` |
| `installations` | `order_id`, `status`, `scheduled_date` |
| `contractor_accounting` | `order_id`, `contractor_id` |
| `users` | `telegram_id` |

---

## 6. API

### 6.1. Что есть (30+ эндпоинтов) ✅

Покрытие хорошее: Health, Auth, Users, Clients, Leads, Measurements, Orders, Installations, Finances, Contractor Accounting, Commission Rates, Documents, Telegram, Notifications, Audit.

### 6.2. Проблемы

| # | Проблема |
|---|----------|
| A1 | **Нет эндпоинта для статуса `MANAGER_ASSIGNED`** — в lead endpoints нет назначения менеджера |
| A2 | **Installation endpoints** используют `contractor` для schedule/complete, но по spec монтаж — отдельная стадия, хотя делает тот же исполнитель |
| A3 | **Contractor Accounting PUT примеры** — request body не показан (пустой JSON комментарий) |
| A4 | **Pagination** — в основном spec используется `page`/`page_size`, в API spec — те же. Единообразно, но примеры разбросаны |
| A5 | **Role в Auth response** — только одна роль `"role": "admin"`. А если пользователь admin + manager? Нужен массив `roles: ["admin", "manager"]` |
| A6 | **Telegram webhook** — endpoint есть, но request body не показан (сказано «стандартный Telegram Update объект») |
| A7 | **`surveyor` role в API** — не соответствует бизнес-ролям (Менеджер выездной) |

### 6.3. Лишних эндпоинтов нет

Все эндпоинты обоснованы бизнес-сценариями.

---

## 7. TELEGRAM

### 7.1. Роли и кнопки ✅

- Главное меню для каждой роли — ✅ правильно
- Callback data в формате `action|entity_type|entity_id` — ✅ единообразно
- Только Inline Keyboard, без /команд — ✅

### 7.2. Проблемы

| # | Проблема |
|---|----------|
| T1 | **Callback data в основном spec (секция 6.5)** богаче, чем в API spec (секция 4). В основном spec: 27 callback-ов. В API spec: 16. В API spec нет: `lead_assign_manager`, `lead_assign_contractor`, `installation_confirm`, `installation_schedule`, `finance_add_expense`, `finance_add_material`, `finance_add_installation`, `contractor_dashboard`, `document_generate_contract`, `document_generate_act` |
| T2 | **telegram_mapping.role** — использует `'surveyor'`, а не `'manager'` |
| T3 | **FSM описана поверхностно** — только в томе 4 (секция 7). Нет деталей по каждому шагу (валидация полей, ошибки, timeout) |
| T4 | **Telegram бот как отдельный контейнер** — поднимается отдельно от backend. Но по архитектуре (том 3), бот — клиент API. Это значит двойная кодовая база или монолит? |

---

## 8. ТЕСТЫ

### 8.1. Уровни ✅

Unit, Integration, E2E, System, Acceptance — все описаны. Smoke checks есть.

### 8.2. Чего не хватает

| # | Пропуск |
|---|---------|
| C1 | **FSM-тесты** — нет сценариев: «начал создание заявки → вышел на середине → вернулся через час». FSM timeout не тестируется |
| C2 | **Telegram callback routing** — нет теста: «пришёл callback с неверным форматом → что происходит?» |
| C3 | **Contractor accounting calculation** — нет теста на корректность расчёта contractor_profit = contractor_amount - materials_cost - installation_cost |
| C4 | **Race condition** — нет теста: «два параллельных запроса на смену статуса одной заявки». В spec сказано «advisory lock», но не протестировано |
| C5 | **Telethon fallback** — нет теста: «Telethon не работает, админ создаёт топик вручную — бот подхватывает» |
| C6 | **Backup integrity** — нет теста: «restore на тестовом стенде → данные совпадают» |
| C7 | **Permission boundary** — нет тестов: «исполнитель пытается открыть контакты клиента → 403», «менеджер пытается открыть чужого клиента → 403» |

---

## 9. ЧТО НУЖНО ИСПРАВИТЬ ПРЯМО СЕЙЧАС (Перед кодингом)

В порядке критичности:

### 🔴 Блокер 1: Устранить ERPNext/FastAPI неопределённость
- **Где:** `lesnitsy-crm-spec.md` — секции 10.1, Этап 1, Итоговые сроки
- **Что сделать:** Убрать все упоминания ERPNext из основного spec. FastAPI — единственный стек. Research report может остаться как аналитика, но не как план действий.

### 🔴 Блокер 2: Унифицировать статус-машину
- **Где:** `stairsos-tom7-api-spec.md` — секция 6
- **Что сделать:** Переписать статусы в API spec в точности как в основном spec: 10 статусов + `MANAGER_ASSIGNED` + `INSTALLATION_SCHEDULED` + `INSTALLATION_DONE`. Убрать `measurement_assigned`, заменить на `measurement_scheduled`. Добавить `cancelled`, `frozen`, `refused`, `transferred`, `rework` как дополнительные.

### 🔴 Блокер 3: Создать таблицу `orders`
- **Где:** `lesnitsy-crm-spec.md` — секция 5
- **Что сделать:** Добавить DDL для таблицы `orders`. Определить, на каком статусе lead становится order (APPROVED? PRODUCTION?). Уточнить FK: `installations.order_id → orders.id`, `contractor_accounting.order_id → orders.id`.

### 🔴 Блокер 4: Разрешить conflict ролей surveyor/manager
- **Где:** Все файлы
- **Что сделать:** 
  - В основном spec: Менеджер (выездной) = executor of measurements. OK.
  - В API spec: заменить `surveyor` на `manager` во всех эндпоинтах и схемах. Убрать отдельную роль surveyor.
  - В `telegram_mapping`: заменить `'surveyor'` на `'manager'`.
  - В API spec таблице Roles: оставить `admin, manager, contractor, partner`.

### 🔴 Блокер 5: Устранить противоречие веб-доступа Исполнителя
- **Где:** `lesnitsy-crm-spec.md` — секции 3 (таблица), 7.1, 7.3, 12
- **Что сделать:** Принять решение: либо Исполнитель имеет веб-кабинет (секция 7.3), либо нет (секция 12). Если да — убрать пункт «Веб-кабинет для исполнителя» из «Что отложено» и исправить таблицу 7.1.

### 🟡 Блокер 6: Добавить недостающие DDL
- **Где:** `lesnitsy-crm-spec.md` — секция 5
- **Что сделать:** Добавить CREATE TABLE для `stages`, `documents`, `price_list`, `surveyors` (если остаётся), `telegram_messages`.

### 🟡 Блокер 7: Исправить финансовую модель (10%)
- **Где:** `lesnitsy-crm-spec.md` — секция 7.5
- **Что сделать:** Либо уточнить, что 70%+20%=90% — это корректно (10% — гарантийный платёж или наличные на месте), либо добавить третий платёж.

### 🟡 Блокер 8: Унифицировать callback data
- **Где:** `stairsos-tom7-api-spec.md` — секция 4
- **Что сделать:** Дополнить список callback-ов до 27 (как в основном spec). Добавить: `lead_assign_manager`, `lead_assign_contractor`, `installation_confirm`, `installation_schedule`, `finance_add_expense`, `finance_add_material`, `finance_add_installation`, `contractor_dashboard`, `document_generate_contract`, `document_generate_act`.

### 🟡 Блокер 9: Исправить секцию 3.9 API spec (задвоение)
- **Где:** `stairsos-tom7-api-spec.md`
- **Что сделать:** Перенумеровать секции. Вынести Documents в 3.12. Навести порядок с JSON-примерами commission-rates.

### 🟢 Блокер 10: Добавить индексы в БД
- **Где:** `lesnitsy-crm-spec.md` — секция 5
- **Что сделать:** Добавить CREATE INDEX для всех ключевых полей (status, FK, created_at, manager_id, partner_id, contractor_id).

### 🟢 Блокер 11: Уточнить users.telegram_ids
- **Где:** `lesnitsy-crm-spec.md` — секция 5.3
- **Что сделать:** Один TG ID на учётную запись (как сейчас) или массив (как в уточнениях). Принять решение и привести к единому виду.

---

## 10. ГОТОВНОСТЬ К РЕАЛИЗАЦИИ

| Критерий | Оценка |
|----------|--------|
| Бизнес-логика продумана | 9/10 |
| Роли и права | 6/10 (конфликт surveyor/manager) |
| Статус-машина | 4/10 (разные версии в документах) |
| База данных | 5/10 (нет orders, нет DDL для 5 таблиц) |
| API | 7/10 (отличное покрытие, но конфликт статусов) |
| Telegram | 8/10 (подробно, но callback data неполные) |
| Тесты | 6/10 (хорошая структура, но нет FSM/race/permission тестов) |
| Инфраструктура | 8/10 (Docker, backup, DR — хорошо) |
| Согласованность документов | 4/10 (7 критических противоречий) |

### 🏆 ИТОГОВАЯ ОЦЕНКА: **5.5 / 10**

**Вердикт:** Брать и писать код НЕЛЬЗЯ в текущем состоянии.

**Причина:** 4 блокера (ERPNext-вилка, статус-машина, orders table, surveyor/manager conflict) приведут к тому, что код, написанный сегодня, придётся переписывать завтра. Документы противоречат друг другу в фундаментальных вещах.

**Что делать:** 
1. Исправить 5 🔴 блокеров (1-2 часа работы с документами)
2. Исправить 4 🟡 блокера (1 час)
3. Исправить 2 🟢 блокера (30 мин)
4. **После исправлений — повторная оценка: 8.5/10, можно кодить**
