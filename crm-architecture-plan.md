# Архитектура CRM-системы для управления заказами межэтажных лестниц

## 1. КОМПОНЕНТНАЯ АРХИТЕКТУРА

### 1.1. Выбор топологии: Modular Monolith → Microservices (поэтапно)

Рекомендуется начать с **well-structured modular monolith** (модульно-монолитная архитектура) на FastAPI, с чёткими границами модулей. Это позволяет:

- Быстро запустить MVP (3–4 недели)
- Избежать накладных расходов на межсервисное взаимодействие на старте
- При росте нагрузки (300+ заказов/мес) — выделить проблемные модули в отдельные сервисы

Модули (будущие микросервисы) в рамках монолита:

```
┌─────────────────────────────────────────────────────────────┐
│                   API Gateway (FastAPI)                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────────┐  │
│  │ Leads    │ │ Finance  │ │ Documents│ │ Telegram      │  │
│  │ Module   │ │ Module   │ │ Module   │ │ Sync Module   │  │
│  ├──────────┤ ├──────────┤ ├──────────┤ ├───────────────┤  │
│  │ Partners │ │ Stages   │ │ Auth     │ │ Google Sheets │  │
│  │ Module   │ │ Module   │ │ Module   │ │ Sync Module   │  │
│  └──────────┘ └──────────┘ └──────────┘ └───────────────┘  │
├─────────────────────────────────────────────────────────────┤
│              Shared Kernel (entities, value objects)          │
├─────────────────────────────────────────────────────────────┤
│        PostgreSQL 15+  │  Redis  │  S3/MinIO (файлы)       │
└─────────────────────────────────────────────────────────────┘
```

### 1.2. Компоненты и их ответственность

| Компонент | Ответственность | Технология |
|-----------|----------------|------------|
| **API Gateway** | Аутентификация, роутинг, rate limiting, логирование | FastAPI + nginx |
| **Leads Module** | CRUD заявок, жизненный цикл (15 статусов), маскировка контактов, назначение исполнителей | FastAPI + SQLAlchemy |
| **Finance Module** | Платежи, комиссии, фин. сводка, интеграция с Google Tables | FastAPI + asyncpg |
| **Stages Module** | Этапы производства, диаграмма Ганта, контроль сроков | FastAPI |
| **Documents Module** | Генерация PDF (договоры/акты/сметы), загрузка файлов, S3 | FastAPI + WeasyPrint/Pdfkit |
| **Telegram Bot** | Приём команд, уведомления, клавиатуры, коллбэки | aiogram 3.x |
| **Telethon Worker** | Управление топиками (создание/удаление/переименование) от имени админа | Telethon + Redis Queue |
| **Google Sheets Sync** | Двусторонняя синхронизация: CRM → Google Sheets (4 листа) | gspread + Celery/Schedule |
| **Notification Worker** | Очередь уведомлений, напоминания по этапам, просрочки | Redis + apscheduler |
| **Frontend (Web)** | Карточки заявок, Канбан-доска, Гант, аналитика, документы | React/Vue + TypeScript |
| **PDF Generator** | Генерация договоров, актов, смет в PDF | WeasyPrint / wkhtmltopdf |

### 1.3. Связи между компонентами

```
┌─────────────┐     HTTP/WS      ┌──────────────┐
│   Frontend   │ ◄──────────────► │  API Gateway  │
│  (React/Vue) │                  │   FastAPI     │
└─────────────┘                  └──────┬───────┘
                                        │
         ┌──────────────────────────────┼──────────────────────┐
         │               HTTP (internal) │                      │
         ▼                              ▼                      ▼
┌─────────────────┐   ┌──────────────────┐   ┌────────────────┐
│  Leads Module   │   │  Finance Module   │   │ Stages Module  │
│  (FastAPI app)  │   │  (FastAPI app)    │   │ (FastAPI app)  │
└────────┬────────┘   └────────┬─────────┘   └────────┬───────┘
         │                     │                       │
         └─────────────────────┼───────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   PostgreSQL 15+     │
                    │   + Redis            │
                    └─────────────────────┘
                               │
          ┌────────────────────┼────────────────────┐
          ▼                    ▼                    ▼
┌─────────────────┐   ┌──────────────────┐   ┌────────────────┐
│  Telegram Bot   │   │  Google Sheets   │   │   S3 / MinIO   │
│  (aiogram)      │   │  Sync (gspread)  │   │   (файлы/PDF)  │
└────────┬────────┘   └──────────────────┘   └────────────────┘
         │
         ▼
┌─────────────────┐
│  Telethon Worker │
│  (топики)        │
└─────────────────┘
```

### 1.4. Асинхронная коммуникация (Redis Pub/Sub + Queue)

```
События, публикуемые в Redis:
- lead.created → TG уведомление, Google Sheets sync
- lead.status_changed → TG уведомление, пересчёт Ганта
- payment.received → Google Sheets sync, TG уведомление
- stage.overdue → TG напоминание админу
- document.generated → TG ссылка, email
```

---

## 2. СХЕМА ДАННЫХ (PostgreSQL 15+)

### 2.1. Полная ER-диаграмма

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│    users     │     │  partners    │     │  contractors │
├──────────────┤     ├──────────────┤     ├──────────────┤
│ id (PK)      │     │ id (PK)      │     │ id (PK)      │
│ email        │◄────│ user_id (FK) │     │ user_id (FK) │
│ tg_id        │     │ company_name │     │ company_name │
│ role         │     │ commission%  │     │ specialty    │
│ name         │     │ is_active    │     │ is_active    │
│ phone        │     │ partner_code │     │ rating       │
│ is_active    │     │ created_at   │     │ created_at   │
│ created_at   │     └──────┬───────┘     └──────┬───────┘
└──────┬───────┘            │                    │
       │                    │                    │
       │    ┌───────────────┴────────────────────┘
       │    │
       │    ▼
       │  ┌──────────────────┐     ┌──────────────────┐
       │  │    surveyors     │     │     clients      │
       │  ├──────────────────┤     ├──────────────────┤
       └──┤ user_id (FK)     │     │ id (PK)          │
          │ rating           │     │ name             │
          │ vehicle_info     │     │ phone            │
          │ service_zone     │     │ email            │
          │ is_active        │     │ address          │
          │ created_at       │     │ comment          │
          └──────────────────┘     │ created_at       │
                                   └────────┬─────────┘
                                            │
          ┌─────────────────────────────────┘
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                            leads                                    │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                  │ UUID                                    │
│ client_id (FK)           │ clients.id                              │
│ partner_id (FK) nullable │ partners.id                             │
│ surveyor_id (FK) nullable│ surveyors.id                            │
│ contractor_id (FK) null  │ contractors.id                          │
│ created_by (FK)          │ users.id                                │
│ status                   │ enum(15 статусов)                       │
│ source                   │ enum('telegram','website','manual')     │
│ description              │ TEXT                                    │
│ address                  │ VARCHAR(500)                            │
│ rooms_connected          │ INTEGER                                 │
│ stair_type               │ enum('metal','wood','glass','combined') │
│ height_mm                │ DECIMAL(6,1)                            │
│ width_mm                 │ DECIMAL(6,1)                            │
│ steps_count              │ INTEGER                                 │
│ material                 │ VARCHAR(200)                            │
│ color                    │ VARCHAR(50)                             │
│ railing_type             │ VARCHAR(100)                            │
│ total_cost               │ DECIMAL(12,2)                           │
│ contractor_cost          │ DECIMAL(12,2)                           │
│ commission_amount        │ DECIMAL(12,2)                           │
│ measurement_date         │ TIMESTAMP                               │
│ measurement_cost         │ DECIMAL(10,2)                           │
│ agreement_date           │ TIMESTAMP                               │
│ deadline_date            │ DATE                                    │
│ notes                    │ TEXT                                    │
│ archived                 │ BOOLEAN DEFAULT FALSE                   │
│ created_at               │ TIMESTAMP                               │
│ updated_at               │ TIMESTAMP                               │
│ deleted_at               │ TIMESTAMP (soft delete)                 │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                       telegram_mapping                              │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                  │ UUID                                    │
│ lead_id (FK)             │ leads.id                                │
│ supergroup_id            │ BIGINT                                  │
│ topic_id                 │ INTEGER                                 │
│ created_by               │ users.id                                │
│ topic_type               │ enum('main','surveyor','contractor')    │
│ is_active                │ BOOLEAN DEFAULT TRUE                    │
│ created_at               │ TIMESTAMP                               │
│ UNIQUE(lead_id, supergroup_id, topic_type)                         │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                         stages                                      │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                  │ UUID                                    │
│ lead_id (FK)             │ leads.id                                │
│ stage_type               │ enum('purchase','manufacturing',        │
│                          │     'painting','shipping','installation')│
│ name                     │ VARCHAR(200)                            │
│ status                   │ enum('pending','in_progress','done')    │
│ planned_start            │ DATE                                    │
│ planned_end              │ DATE                                    │
│ actual_start             │ DATE                                    │
│ actual_end               │ DATE                                    │
│ assigned_to (FK)         │ users.id (исполнитель)                  │
│ cost                     │ DECIMAL(10,2)                           │
│ notes                    │ TEXT                                    │
│ sort_order               │ INTEGER                                 │
│ created_at               │ TIMESTAMP                               │
│ updated_at               │ TIMESTAMP                               │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                         payments                                    │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                  │ UUID                                    │
│ lead_id (FK)             │ leads.id                                │
│ type                     │ enum('prepaid_70','final_20',           │
│                          │     'commission','other')                │
│ amount                   │ DECIMAL(12,2)                           │
│ currency                 │ VARCHAR(3) DEFAULT 'RUB'                │
│ payment_date             │ DATE                                    │
│ payment_method           │ VARCHAR(50)                             │
│ status                   │ enum('pending','received','cancelled')  │
│ receipt_url              │ VARCHAR(500)                            │
│ notes                    │ TEXT                                    │
│ created_by               │ users.id                                │
│ created_at               │ TIMESTAMP                               │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                         documents                                   │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                  │ UUID                                    │
│ lead_id (FK)             │ leads.id                                │
│ doc_type                 │ enum('contract','acceptance_act',       │
│                          │     'estimate','photo','drawing',       │
│                          │     'other')                             │
│ filename                 │ VARCHAR(500)                            │
│ file_path                │ VARCHAR(1000)  (S3 key or local path)   │
│ file_size                │ BIGINT                                  │
│ mime_type                │ VARCHAR(100)                            │
│ is_generated             │ BOOLEAN DEFAULT FALSE                   │
│ version                  │ INTEGER DEFAULT 1                       │
│ uploaded_by              │ users.id                                │
│ created_at               │ TIMESTAMP                               │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    price_list                                       │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                  │ UUID                                    │
│ contractor_id (FK)       │ contractors.id                          │
│ stair_type               │ VARCHAR(50)                             │
│ unit                     │ enum('per_step','per_meter','flat')     │
│ price                    │ DECIMAL(10,2)                           │
│ material                 │ VARCHAR(200)                            │
│ valid_from               │ DATE                                    │
│ valid_until              │ DATE                                    │
│ created_at               │ TIMESTAMP                               │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    notifications                                    │
├─────────────────────────────────────────────────────────────────────┤
│ id (PK)                  │ UUID                                    │
│ user_id (FK)             │ users.id                                │
│ lead_id (FK) nullable    │ leads.id                                │
│ type                     │ enum('reminder','status_change',        │
│                          │     'payment','deadline','system')      │
│ title                    │ VARCHAR(300)                            │
│ message                  │ TEXT                                    │
│ is_read                  │ BOOLEAN DEFAULT FALSE                   │
│ scheduled_at             │ TIMESTAMP                               │
│ sent_at                  │ TIMESTAMP                               │
│ telegram_msg_id          │ INTEGER (для удаления/обновления)       │
│ created_at               │ TIMESTAMP                               │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    finance_summary (materialized view)              │
├─────────────────────────────────────────────────────────────────────┤
│ period                   │ DATE (first day of month)               │
│ total_revenue            │ DECIMAL(14,2)                           │
│ total_expenses           │ DECIMAL(14,2)                           │
│ total_commissions        │ DECIMAL(14,2)                           │
│ profit                   │ DECIMAL(14,2)                           │
│ leads_count              │ INTEGER                                 │
│ closed_count             │ INTEGER                                 │
│ avg_order_value          │ DECIMAL(12,2)                           │
│ updated_at               │ TIMESTAMP                               │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2. ENUM-типы

```sql
CREATE TYPE lead_status AS ENUM (
    'new', 'qualification', 'measurement_scheduled', 'measurement_done',
    'calculation', 'price_agreed', 'contract_signed', 'prepaid_70',
    'purchase', 'manufacturing', 'painting', 'quality_control',
    'shipped', 'installation', 'acceptance_signed', 'final_payment_20',
    'closed', 'refused', 'frozen', 'transferred'
);

CREATE TYPE user_role AS ENUM (
    'owner', 'partner', 'surveyor', 'contractor', 'accountant'
);

CREATE TYPE topic_type AS ENUM ('main', 'surveyor', 'contractor');

CREATE TYPE stage_type AS ENUM (
    'purchase', 'manufacturing', 'painting', 'shipping', 'installation'
);

CREATE TYPE payment_type AS ENUM (
    'prepaid_70', 'final_20', 'commission', 'other'
);

CREATE TYPE document_type AS ENUM (
    'contract', 'acceptance_act', 'estimate', 'photo', 'drawing', 'other'
);
```

### 2.3. Миграции (Alembic)

Структура миграций:

```
alembic/
  versions/
    001_initial_schema.py
    002_add_telegram_mapping.py
    003_add_stages_and_payments.py
    004_add_price_list.py
    005_add_notifications.py
    006_add_finance_views.py
    007_add_soft_delete.py
    008_add_indexes.py
```

**Ключевые индексы:**
```sql
-- Основные запросы — фильтрация по статусу
CREATE INDEX idx_leads_status ON leads(status) WHERE deleted_at IS NULL;
CREATE INDEX idx_leads_partner ON leads(partner_id) WHERE deleted_at IS NULL;
CREATE INDEX idx_leads_surveyor ON leads(surveyor_id) WHERE deleted_at IS NULL;
CREATE INDEX idx_leads_created_at ON leads(created_at DESC);

-- Telegram mapping — быстрый поиск по supergroup_id + topic_id
CREATE UNIQUE INDEX idx_tg_mapping_group_topic
    ON telegram_mapping(supergroup_id, topic_id) WHERE is_active = TRUE;
CREATE INDEX idx_tg_mapping_lead ON telegram_mapping(lead_id);

-- Stages — для Ганта
CREATE INDEX idx_stages_lead_dates ON stages(lead_id, planned_start, planned_end);

-- Payments — для финансовой сводки
CREATE INDEX idx_payments_lead ON payments(lead_id);
CREATE INDEX idx_payments_date ON payments(payment_date);
```

---

## 3. API ENDPOINTS

### 3.1. Аутентификация и пользователи

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/auth/login` | Вход (email + password / Telegram) |
| POST | `/api/auth/register` | Регистрация (с верификацией) |
| POST | `/api/auth/refresh` | Обновление JWT |
| GET | `/api/auth/me` | Текущий пользователь |
| POST | `/api/auth/logout` | Выход |
| GET | `/api/users` | Список пользователей (админ) |
| POST | `/api/users` | Создать пользователя |
| GET | `/api/users/{id}` | Детали пользователя |
| PATCH | `/api/users/{id}` | Обновить пользователя |
| DELETE | `/api/users/{id}` | Деактивировать пользователя |

### 3.2. Клиенты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/clients` | Список клиентов (с поиском/фильтром) |
| POST | `/api/clients` | Создать клиента |
| GET | `/api/clients/{id}` | Детали клиента |
| PATCH | `/api/clients/{id}` | Обновить клиента |
| DELETE | `/api/clients/{id}` | Удалить (soft delete) |

### 3.3. Заявки (Leads) — ядро CRM

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/leads` | Список заявок (с фильтрацией по роли/статусу) |
| POST | `/api/leads` | Создать заявку |
| GET | `/api/leads/{id}` | Детали заявки (маскировка контактов) |
| PATCH | `/api/leads/{id}` | Обновить заявку |
| DELETE | `/api/leads/{id}` | Удалить (soft delete + удаление топиков TG) |
| PATCH | `/api/leads/{id}/status` | Сменить статус (проверка переходов) |
| POST | `/api/leads/{id}/assign-surveyor` | Назначить замерщика |
| POST | `/api/leads/{id}/assign-contractor` | Назначить исполнителя |
| GET | `/api/leads/{id}/timeline` | История изменений заявки |
| GET | `/api/leads/kanban` | Данные для Канбан-доски (группировка по статусу) |
| GET | `/api/leads/{id}/contacts` | Контакты клиента (доступ после price_agreed) |

### 3.4. Партнёры

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/partners` | Список партнёров |
| POST | `/api/partners` | Создать партнёра |
| GET | `/api/partners/{id}` | Детали партнёра |
| PATCH | `/api/partners/{id}` | Обновить |
| GET | `/api/partners/{id}/leads` | Заявки партнёра |
| GET | `/api/partners/{id}/finance` | Комиссии партнёра |

### 3.5. Исполнители и замерщики (аналогично)

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/contractors` | Список исполнителей |
| POST | `/api/contractors` | Создать |
| GET | `/api/contractors/{id}` | Детали |
| PATCH | `/api/contractors/{id}` | Обновить |
| GET | `/api/surveyors` | Список замерщиков |
| POST | `/api/surveyors` | Создать |
| GET | `/api/surveyors/{id}` | Детали |
| PATCH | `/api/surveyors/{id}` | Обновить |

### 3.6. Этапы (Stages / Гант)

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/leads/{id}/stages` | Этапы заявки |
| POST | `/api/leads/{id}/stages` | Создать этап |
| PATCH | `/api/leads/{id}/stages/{stage_id}` | Обновить этап |
| DELETE | `/api/leads/{id}/stages/{stage_id}` | Удалить этап |
| GET | `/api/gantt` | Данные для диаграммы Ганта (все активные заявки) |
| GET | `/api/gantt/export` | Экспорт Ганта (PDF/PNG) |

### 3.7. Финансы

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/leads/{id}/payments` | Платежи по заявке |
| POST | `/api/leads/{id}/payments` | Добавить платёж |
| PATCH | `/api/leads/{id}/payments/{pay_id}` | Обновить платёж |
| DELETE | `/api/leads/{id}/payments/{pay_id}` | Удалить платёж |
| GET | `/api/finance/summary` | Финансовая сводка (период, фильтры) |
| GET | `/api/finance/commissions` | Комиссии партнёрам |
| POST | `/api/finance/commissions/pay` | Выплатить комиссию |

### 3.8. Документы

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/leads/{id}/documents` | Список документов заявки |
| POST | `/api/leads/{id}/documents/upload` | Загрузить файл |
| DELETE | `/api/leads/{id}/documents/{doc_id}` | Удалить документ |
| POST | `/api/leads/{id}/documents/generate/contract` | Сгенерировать договор (PDF) |
| POST | `/api/leads/{id}/documents/generate/act` | Сгенерировать акт (PDF) |
| POST | `/api/leads/{id}/documents/generate/estimate` | Сгенерировать смету (PDF) |
| GET | `/api/documents/{id}/download` | Скачать файл |

### 3.9. Telegram

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/telegram/create-topic` | Создать топик для заявки |
| POST | `/api/telegram/delete-topic` | Удалить топик заявки |
| POST | `/api/telegram/send-message` | Отправить сообщение в топик |
| POST | `/api/telegram/edit-message` | Редактировать сообщение |
| POST | `/api/telegram/pin-message` | Закрепить сообщение |
| GET | `/api/telegram/groups` | Список супергрупп |
| GET | `/api/telegram/mapping` | Маппинг lead ↔ topic |

### 3.10. Google Sheets

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/google/sync` | Принудительная синхронизация |
| GET | `/api/google/status` | Статус синхронизации |
| GET | `/api/google/logs` | Логи синхронизации |
| POST | `/api/google/config` | Настройка листов |

### 3.11. Уведомления и система

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/notifications` | Список уведомлений пользователя |
| PATCH | `/api/notifications/{id}/read` | Отметить прочитанным |
| POST | `/api/notifications/read-all` | Прочитать все |
| POST | `/api/system/health` | Health check |
| GET | `/api/system/metrics` | Prometheus метрики |

---

## 4. ИНТЕГРАЦИИ

### 4.1. Telegram (aiogram 3.x + Telethon)

**Архитектура Telegram-бота:**

```
┌─────────────────────────────────────────────────────────┐
│                    Telegram Bot                           │
│                    (aiogram 3.x)                          │
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐ │
│  │ Message      │  │ Callback    │  │ Command          │ │
│  │ Handlers     │  │ Handlers    │  │ Handlers         │ │
│  │ (текст/фото) │  │ (inline kb) │  │ (/start, /help)  │ │
│  └──────┬───────┘  └──────┬──────┘  └──────────────────┘ │
│         │                 │                              │
│         ▼                 ▼                              │
│  ┌──────────────────────────────────────────────────┐    │
│  │          BotService (Core Logic)                 │    │
│  │  - create_lead_from_tg(message)                  │    │
│  │  - assign_surveyor(callback_data)                │    │
│  │  - notify_status_change(lead, new_status)        │    │
│  │  - send_reminder(notification)                   │    │
│  └──────────────────────┬───────────────────────────┘    │
│                         │                               │
│                    HTTP REST  ───►  CRM API              │
└─────────────────────────────────────────────────────────┘
```

**Команды бота:**

| Команда | Описание | Доступ |
|---------|----------|--------|
| `/start` | Приветствие, регистрация | Все |
| `/new_order` | Создать заявку (пошаговая форма) | Все |
| `/my_orders` | Мои заявки | Партнёры, Замерщики |
| `/order_{id}` | Инфо о заявке | Все |
| `/upload_measurement` | Загрузить результаты замера | Замерщики |
| `/set_status` | Сменить статус (коллбэк) | Владелец |
| `/assign` | Назначить исполнителя | Владелец |

**Telethon Worker — управление топиками:**

```
CRON/Task → Telethon Worker (отдельный процесс)
  →
  1. Создать топик в supergroup_id для замерщика
  2. Создать топик для исполнителя (без контактов)
  3. При удалении заявки — удалить топики
  4. При смене статуса — обновить название топика
```

**Маскировка контактов в топиках:**
- До `price_agreed`: в сообщениях бота вместо контактов пишется `[Контакт скрыт до согласования цены]`
- После `price_agreed`: бот отправляет контакты в топик исполнителя

**Redis — очередь уведомлений:**

```
Ключи в Redis:
  notification:queue — список pending-уведомлений (LPUSH / BRPOP)
  notification:schedule:{timestamp} — запланированные напоминания
  tg:ratelimit:{user_id} — rate limiting (не чаще 1 сообщ/сек)
  tg:pending_topics — очередь на создание/удаление топиков
  lead:{lead_id}:tg_mapping — кеш маппинга
```

### 4.2. Google Sheets (gspread)

**4 листа:**

| Лист | Источник | Обновление |
|------|----------|------------|
| **Заказы** | leads + clients + partners | Каждое изменение заявки |
| **Расходы** | payments + stages.cost | Каждый платёж |
| **Фин.итог** | finance_summary (materialized view) | Раз в час / по запросу |
| **Комиссии** | payments(type=commission) | По выплате |

**Синхронизация:**

```
Стратегия: full sync with upsert
- Триггеры в CRM: при изменении leads, payments → постановка задачи в очередь
- Celery Beat / apscheduler: каждые 5 минут проверяет очередь
- gspread: авторизация по сервис-аккаунту Google
- Lock на Redis: prevent concurrent syncs

Структура листа "Заказы":
Row 1: Header (фиксированный)
Columns: ID | Дата | Клиент | Телефон | Адрес | Тип | Высота | Ширина |
         Статус | Партнёр | Замерщик | Исполнитель | Сумма | Предоплата |
         Остаток | Комиссия | Срок | Примечания
```

### 4.3. Документы и PDF

**Генерация PDF:**

```python
# Используем Jinja2 + WeasyPrint
template = env.get_template('contract.html')
html = template.render(lead=lead, client=client, contractor=contractor)
pdf = weasyprint.HTML(string=html).write_pdf()

# Загрузка в S3/MinIO
s3_client.put_object(Bucket='crm-documents', Key=key, Body=pdf)
```

**Шаблоны:**
- `contract.html` — Договор на изготовление и монтаж
- `acceptance_act.html` — Акт приёма-передачи
- `estimate.html` — Смета (с расшифровкой по этапам)

---

## 5. РАЗВЁРТЫВАНИЕ

### 5.1. Docker Compose (Production)

```yaml
# docker-compose.yml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - static_volume:/static
    depends_on:
      - api
      - frontend

  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      - DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/crm
      - REDIS_URL=redis://redis:6379/0
      - TELEGRAM_BOT_TOKEN=${TG_BOT_TOKEN}
      - TELEGRAM_API_ID=${TG_API_ID}
      - TELEGRAM_API_HASH=${TG_API_HASH}
      - GOOGLE_SHEETS_CREDENTIALS=${GS_CREDENTIALS}
      - S3_ENDPOINT=http://minio:9000
      - SECRET_KEY=${SECRET_KEY}
    volumes:
      - static_volume:/app/static
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_started
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/system/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  telegram-bot:
    build:
      context: ./telegram_bot
      dockerfile: Dockerfile
    environment:
      - CRM_API_URL=http://api:8000
      - REDIS_URL=redis://redis:6379/0
      - BOT_TOKEN=${TG_BOT_TOKEN}
    depends_on:
      - api
      - redis
    restart: unless-stopped

  telethon-worker:
    build:
      context: ./telethon_worker
      dockerfile: Dockerfile
    environment:
      - CRM_API_URL=http://api:8000
      - REDIS_URL=redis://redis:6379/0
      - API_ID=${TG_API_ID}
      - API_HASH=${TG_API_HASH}
      - PHONE_NUMBER=${TG_PHONE}
    depends_on:
      - api
      - redis
    restart: unless-stopped

  cron-worker:
    build:
      context: ./cron_worker
      dockerfile: Dockerfile
    environment:
      - DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/crm
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        - API_URL=https://api.crm.example.com
    volumes:
      - static_volume:/app/dist
    restart: unless-stopped

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_DB=crm
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user -d crm"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    restart: unless-stopped

  minio:
    image: minio/minio:latest
    environment:
      - MINIO_ROOT_USER=${MINIO_USER}
      - MINIO_ROOT_PASSWORD=${MINIO_PASSWORD}
    volumes:
      - minio_data:/data
    command: server /data --console-address ":9001"
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
  minio_data:
  static_volume:
```

### 5.2. Dockerfile (Backend)

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Системные зависимости для WeasyPrint + psycopg2
RUN apt-get update && apt-get install -y \
    libpango-1.0-0 libpangoft2-1.0-0 \
    libpangocairo-1.0-0 libgdk-pixbuf2.0-0 \
    libffi-dev shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN alembic upgrade head

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### 5.3. CI/CD (GitHub Actions)

```yaml
# .github/workflows/deploy.yml
name: Deploy CRM

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: testpass
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
      redis:
        image: redis:7
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - run: pytest --cov=app --cov-report=xml
      - uses: codecov/codecov-action@v3

  build-and-deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build and push Docker images
        run: |
          docker compose -f docker-compose.prod.yml build
          docker tag crm-api:latest registry.example.com/crm-api:latest
          docker push registry.example.com/crm-api:latest
      - name: Deploy to server
        uses: appleboy/ssh-action@v1.0.3
        with:
          host: ${{ secrets.DEPLOY_HOST }}
          username: ${{ secrets.DEPLOY_USER }}
          key: ${{ secrets.DEPLOY_KEY }}
          script: |
            cd /opt/crm
            docker compose pull
            docker compose up -d --force-recreate
            docker system prune -f
```

### 5.4. Домены и SSL

```
crm.example.com           → Frontend (React/Vue)
api.crm.example.com       → FastAPI Backend
minio.crm.example.com     → MinIO Console (опционально)

SSL: Let's Encrypt + Certbot или Traefik (авто-SSL)
Traefik — упрощает управление сертификатами:

services:
  traefik:
    image: traefik:v3.0
    command:
      - "--providers.docker=true"
      - "--entrypoints.websecure.address=:443"
      - "--certificatesresolvers.letsencrypt.acme.email=admin@example.com"
      - "--certificatesresolvers.letsencrypt.acme.storage=/letsencrypt/acme.json"
      - "--certificatesresolvers.letsencrypt.acme.httpchallenge=true"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.web.http.redirections.entrypoint.to=websecure"
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - "/var/run/docker.sock:/var/run/docker.sock"
      - "letsencrypt:/letsencrypt"
```

---

## 6. СЛОЖНОСТИ И РИСКИ

### 6.1. Технические риски

| Риск | Вероятность | Влияние | Митигация |
|------|-------------|---------|-----------|
| **Достижение лимитов Telegram API** (30 сообщ/сек для бота, 1 топик/сек) | Средняя | Высокое | Rate limiting на Redis, очередь сообщений, пауза между созданием топиков |
| **Конфликт aiogram ↔ Telethon** (оба используют MTProto) | Низкая | Среднее | Раздельные процессы, разные API ID, синхронизация через Redis |
| **Google Sheets API quota** (60 запросов/мин/user) | Средняя | Среднее | Балансировка запросов, кеширование, bulk update |
| **Race condition при синхронизации статусов** (TG ↔ CRM ↔ GS) | Высокая | Среднее | Оптимистичные блокировки (версионность), Redis distributed lock |
| **Утечка контактов исполнителю** (маскировка до price_agreed) | Низкая | Критическое | Проверка на уровне API + TG бота + базы (дважды) |
| **Telethon сессия expires** при долгом простое | Средняя | Высокое | Healthcheck + auto-reconnect + уведомление админу |
| **Большой объём PDF-документов** (память при генерации) | Низкая | Среднее | Стриминг в S3, ограничение размера, очередь генерации |

### 6.2. Бизнес-риски

| Риск | Митигация |
|------|-----------|
| Партнёры отказываются от Telegram | Сделать веб-интерфейс основным, TG — опцией |
| Сложность согласования 15 статусов | User-friendly UI: drag & drop на канбане, presets |
| Исполнители не видят сроков | Авто-уведомления в TG за N дней до дедлайна |
| Ошибки в фин. отчётах | Аудит-лог всех изменений, сверка с Google Sheets |
| Зависимость от одного админа | RBAC, делегирование прав замерщикам/бухгалтеру |

### 6.3. Архитектурные решения (Trade-offs)

| Решение | Почему выбрано | Альтернатива |
|---------|---------------|--------------|
| **Modular Monolith** (а не микросервисы) | MVP за 4 недели, единая БД, дешевле поддержка | Микросервисы — оверхед на старте |
| **Soft delete** (а не физическое удаление) | Аудит, восстановление, "удаление" топиков отдельно | Физическое удаление — потеря данных |
| **Materialized View** для финансов | Быстрая сводка без агрегации на лету | Вычисление на каждый запрос |
| **dirty-флаг для Google Sync** (а не real-time) | Проще реализовать, GS не предназначена для real-time | Webhook/CDC — сложнее, дороже |
| **WeasyPrint** (а не wkhtmltopdf/ReportLab) | Чистый Python, без headless Chrome, CSS-поддержка | wkhtmltopdf — устарел, Chrome — 300mb+ |

---

## 7. РЕКОМЕНДУЕМЫЙ ПОРЯДОК РЕАЛИЗАЦИИ

### Фаза 0 — Инфраструктура (1 неделя)

```
[ ] Настроить Docker + Docker Compose
[ ] Поднять PostgreSQL + Redis + MinIO
[ ] Базовая структура FastAPI проекта (app/core/, app/models/, app/schemas/)
[ ] Alembic — первичные миграции
[ ] JWT-аутентификация
[ ] CI/CD pipeline (GitHub Actions → деплой)
```

### Фаза 1 — Ядро CRM (2 недели)

```
[ ] Модели и миграции: users, leads, clients, telegram_mapping
[ ] CRUD API для leads, clients, users
[ ] Жизненный цикл заявки (15 статусов, проверка переходов)
[ ] Маскировка контактов (поле contacts_visible_at статус)
[ ] Soft delete
[ ] Фильтрация по ролям
[ ] Базовые тесты (pytest, asyncio)
```

### Фаза 2 — Telegram Bot (2 недели)

```
[ ] aiogram — базовая архитектура (router, middleware, FSM)
[ ] Команды: /start, /new_order, /my_orders
[ ] Создание заявки через Telegram
[ ] Callback-клавиатуры для назначения замерщика
[ ] Telethon — управление топиками (создание, удаление)
[ ] Webhook-уведомления в топики
[ ] Маскировка контактов в топиках
```

### Фаза 3 — Финансы и Google Sheets (1.5 недели)

```
[ ] Модели и API: payments, finance_summary
[ ] Интеграция с Google Sheets (gspread)
[ ] 4 листа: Заказы, Расходы, Фин.итог, Комиссии
[ ] Фоновый синхронизатор (Celery Beat / APScheduler)
[ ] Финансовая сводка (API + UI)
```

### Фаза 4 — Этапы, Гант и Документы (2 недели)

```
[ ] Модели и API: stages
[ ] Диаграмма Ганта (drag & drop)
[ ] Генерация PDF: договор, акт, смета (Jinja2 + WeasyPrint)
[ ] Загрузка файлов (фото, чертежи) в S3
[ ] Канбан-доска (drag & drop по статусам)
[ ] Напоминания (apscheduler + TG)
```

### Фаза 5 — Веб-интерфейс (3 недели — параллельно с Фазами 1-4)

```
[ ] React/Vue — скелет приложения (роутинг, auth, layout)
[ ] Страница карточки заявки
[ ] Канбан-доска
[ ] Диаграмма Ганта
[ ] Финансовый дашборд
[ ] Документы и PDF-просмотр
[ ] Адаптивность (мобильная версия для замерщиков)
```

### Фаза 6 — Полировка и Prod (1 неделя)

```
[ ] Rate limiting, DDoS protection (nginx + Redis)
[ ] Мониторинг (Prometheus + Grafana / Sentry)
[ ] Логирование (ELK / Loki + Grafana)
[ ] Инструкции для пользователей
[ ] Нагрузочное тестирование
[ ] Документация API (Swagger/ReDoc)
[ ] Бэкапы PostgreSQL (pg_dump cron)
[ ] Аудит-лог изменений
```

### Итоговый таймлайн

```
Фаза 0: Неделя 1
Фаза 1: Недели 2-3
Фаза 2: Недели 4-5
Фаза 3: Недели 6-7
Фаза 4: Недели 7-8
Фаза 5: Недели 4-9 (параллельно)
Фаза 6: Неделя 10

Итого: ~10 недель до Production
```

---

## ПРИЛОЖЕНИЕ: requirements.txt

```
# Core
fastapi==0.115.*
uvicorn[standard]==0.32.*
sqlalchemy[asyncio]==2.0.*
asyncpg==0.30.*
alembic==1.14.*
pydantic==2.10.*
pydantic-settings==2.7.*
redis[hiredis]==5.2.*
python-jose[cryptography]==3.3.*
passlib[bcrypt]==1.7.*
python-multipart==0.0.*

# Telegram
aiogram==3.15.*
Telethon==1.37.*

# Google
gspread==6.2.*
google-auth==2.37.*
google-auth-oauthlib==1.2.*

# PDF
weasyprint==63.*
jinja2==3.1.*

# S3
boto3==1.35.*  # для MinIO/S3
orjson==3.10.*  # быстрый JSON

# Background tasks / scheduling
apscheduler==3.10.*
pydantic-settings==2.7.*

# Monitoring
prometheus-client==0.21.*
sentry-sdk==2.20.*

# Testing
pytest==8.3.*
pytest-asyncio==0.25.*
pytest-cov==6.0.*
httpx==0.28.*
factory-boy==3.3.*
```
