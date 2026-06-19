# ПЛАН РАЗРАБОТКИ CRM ЛЕСТНИЦ

## 🏗️ СТРУКТУРА ПРОЕКТА

```
stairs-crm/
├── docker-compose.yml          # 3 сервиса: backend, frontend, postgres
├── .env                        # переменные (секреты, JWT secret, DB pass)
│
├── backend/
│   ├── Dockerfile              # python:3.13-slim + FastAPI
│   ├── pyproject.toml          # зависимости (FastAPI, SQLAlchemy, Alembic, asyncpg)
│   ├── alembic.ini
│   ├── alembic/
│   │   └── versions/           # миграции
│   ├── app/
│   │   ├── main.py             # entry point FastAPI
│   │   ├── config.py           # настройки из .env
│   │   ├── database.py         # подключение БД
│   │   ├── dependencies.py     # DI: get_db, get_current_user
│   │   │
│   │   ├── models/             # SQLAlchemy модели
│   │   │   ├── __init__.py
│   │   │   ├── user.py         # users, partners
│   │   │   ├── client.py       # clients, leads
│   │   │   ├── deal.py         # quotes, contracts, payments
│   │   │   ├── document.py     # documents, lead_log
│   │   │   ├── catalog.py      # materials, product_catalog, options
│   │   │   ├── service.py      # services, delivery_zones, fittings
│   │   │   └── reference.py    # config_coeffs, stair_components, glass
│   │   │
│   │   ├── schemas/            # Pydantic схемы (валидация ввода/вывода)
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── client.py
│   │   │   ├── deal.py
│   │   │   └── finance.py
│   │   │
│   │   ├── routers/            # эндпоинты по модулям
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # /api/auth/*
│   │   │   ├── users.py        # /api/users/*
│   │   │   ├── clients.py      # /api/clients/*
│   │   │   ├── deals.py        # /api/deals/* (КП, договоры, платежи)
│   │   │   ├── documents.py    # /api/documents/*
│   │   │   ├── finance.py      # /api/finance/* (комиссии, аналитика)
│   │   │   ├── admin.py        # /api/admin/* (управление системой)
│   │   │   └── dashboard.py    # /api/dashboard/* (канбан, отчёты)
│   │   │
│   │   ├── services/           # бизнес-логика
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── client_service.py
│   │   │   ├── finance_service.py
│   │   │   └── document_service.py
│   │   │
│   │   └── utils/
│   │       ├── security.py     # JWT, хеши, PIN
│   │       └── permissions.py  # проверка ролей (RoleChecker)
│   │
│   └── static/                 # dev-режим: статика фронта
│
├── frontend/
│   ├── Dockerfile              # nginx:alpine + static build
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   │
│   ├── public/
│   │   └── favicon.svg
│   │
│   └── src/
│       ├── main.ts             # entry
│       ├── App.vue             # корневой компонент + роутинг
│       ├── router.ts           # Vue Router (страницы по ролям)
│       ├── api/                # HTTP-клиенты
│       │   ├── client.ts       # axios instance + JWT interceptors
│       │   ├── auth.ts
│       │   ├── clients.ts
│       │   ├── deals.ts
│       │   ├── finance.ts
│       │   ├── documents.ts
│       │   └── admin.ts
│       │
│       ├── stores/             # Pinia stores (состояние)
│       │   ├── auth.ts
│       │   ├── clients.ts
│       │   └── kanban.ts
│       │
│       ├── components/         # переиспользуемые компоненты
│       │   ├── layout/
│       │   │   ├── AppSidebar.vue
│       │   │   ├── AppHeader.vue
│       │   │   └── AppLayout.vue
│       │   ├── ui/
│       │   │   ├── StatusBadge.vue    # цветной значок статуса
│       │   │   ├── ClientCard.vue     # карточка клиента
│       │   │   ├── KanbanColumn.vue   # колонка канбана
│       │   │   ├── KanbanCard.vue     # карточка в канбане
│       │   │   ├── FileUpload.vue     # загрузка документов
│       │   │   ├── FinanceTable.vue   # таблица с суммами
│       │   │   └── ConfirmDialog.vue  # модалка подтверждения
│       │   └── forms/
│       │       ├── ClientForm.vue     # создание/редактирование клиента
│       │       ├── DealForm.vue       # создание сделки
│       │       └── LoginForm.vue      # форма входа PIN
│       │
│       ├── views/              # страницы по ролям
│       │   ├── auth/
│       │   │   └── LoginView.vue
│       │   ├── admin/
│       │   │   ├── AdminDashboard.vue    # сводка
│       │   │   ├── AdminUsers.vue        # управление пользователями
│       │   │   ├── AdminRoles.vue        # роли и проценты
│       │   │   └── AdminSettings.vue     # настройки
│       │   ├── manager/
│       │   │   ├── LeadsList.vue         # список лидов
│       │   │   └── NewLead.vue           # создание лида
│       │   ├── surveyor/
│       │   │   ├── MyClients.vue         # мои клиенты
│       │   │   └── Measurements.vue      # внесение замеров
│       │   ├── manufacturer/
│       │   │   ├── InProduction.vue      # в производстве
│       │   │   └── DocsApproval.vue      # согласование документов
│       │   └── shared/
│       │       ├── ClientDetail.vue      # карточка клиента (детально)
│       │       ├── KanbanBoard.vue       # канбан-доска
│       │       └── Notifications.vue     # уведомления
│       │
│       └── utils/
│           ├── constants.ts    # статусы, роли, цвета
│           └── helpers.ts      # форматирование дат, денег
│
└── docs/                       # документация
    ├── brief.md
    ├── stack.md
    ├── plan.md
    └── erd.md
```

---

## 🔌 ОСНОВНЫЕ API ЭНДПОИНТЫ

### Auth
```
POST /api/auth/login           # PIN-код → JWT access + refresh
POST /api/auth/refresh          # refresh token → новый access
GET  /api/auth/me               # текущий пользователь
```

### Clients (клиенты и лиды)
```
GET    /api/clients             # список (фильтр по роли, статусу)
POST   /api/clients             # создание лида
GET    /api/clients/{id}        # карточка клиента
PATCH  /api/clients/{id}        # обновление (статус, ответственный)
DELETE /api/clients/{id}        # удаление (только admin)
```

### Deals (сделки: КП, договоры, платежи)
```
GET    /api/deals?client_id=X   # сделки клиента
POST   /api/deals               # создание сделки (договор)
PATCH  /api/deals/{id}          # обновление (оплата, статус)
GET    /api/deals/{id}/payments       # этапы оплаты
POST   /api/deals/{id}/payments       # отметить оплату
```

### Documents
```
POST   /api/documents/upload    # загрузка файла
GET    /api/documents?deal_id=X # список документов
DELETE /api/documents/{id}      # удалить
```

### Finance
```
GET    /api/finance/commissions        # отчёт по комиссиям
GET    /api/finance/deals-summary      # сводка (суммы, предоплаты)
GET    /api/finance/partner/{id}       # что заработал партнёр
```

### Admin
```
GET    /api/admin/users          # все пользователи
POST   /api/admin/users          # создать пользователя + PIN
PATCH  /api/admin/users/{id}     # изменить роль/процент
DELETE /api/admin/users/{id}     # удалить
GET    /api/admin/roles          # список ролей с правами
PATCH  /api/admin/settings       # настройки системы
```

### Dashboard
```
GET    /api/dashboard/kanban?role=X    # данные для канбан-доски
GET    /api/dashboard/stats            # статистика (по датам)
```

---

## 🐳 DOCKER COMPOSE

```yaml
# docker-compose.yml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: stairs_crm
      POSTGRES_USER: stairs
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "127.0.0.1:5432:5432"   # только localhost
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U stairs"]
      interval: 10s

  backend:
    build: ./backend
    environment:
      DATABASE_URL: postgresql+asyncpg://stairs:${DB_PASSWORD}@postgres:5432/stairs_crm
      JWT_SECRET: ${JWT_SECRET}
      PIN_SALT: ${PIN_SALT}
      CORS_ORIGINS: http://localhost:3000,https://app.spbstairs.info
    depends_on:
      postgres:
        condition: service_healthy
    ports:
      - "127.0.0.1:8080:8080"   # Caddy проксирует на :8080
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "127.0.0.1:3000:80"     # nginx статика
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  pgdata:
```

**RAM при старте:** PostgreSQL ~150MB + FastAPI ~70MB + nginx ~15MB = **~235MB**

---

## 🔐 АУТЕНТИФИКАЦИЯ И РОЛИ

**JWT Access Token:** 15 минут
**JWT Refresh Token:** 7 дней (httpOnly cookie)

Проверка ролей — через dependency:
```python
# /app/dependencies.py
RoleChecker = Annotated[str, Depends(check_role(["admin", "manager", ...]))]
```

**RLS в PostgreSQL** (перспектива):
```sql
-- замерщик видит только своих клиентов
CREATE POLICY surveyor_policy ON clients
  FOR ALL
  USING (responsible_id = current_user_id());
```

---

## 🎯 ПЛАН РАЗРАБОТКИ MVP

### Этап 1: Инфраструктура (задачи 1-3)

| # | Задача | Агент | Модель | Время |
|---|---|---|---|---|
| 1 | Создать репозиторий, структуру папок, docker-compose | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |
| 2 | Backend: FastAPI entry + config + database + миграции Alembic | 🤖 Hermes | 🔵 DeepSeek Coder | 30 мин |
| 3 | Backend: SQLAlchemy модели (21 таблица) | 🤖 Hermes | 🔵 DeepSeek Coder | 30 мин |

### Этап 2: Авторизация (задачи 4-6)

| # | Задача | Агент | Модель | Время |
|---|---|---|---|---|
| 4 | Backend: JWT auth + PIN login + refresh | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |
| 5 | Backend: RoleChecker + permissions | 🤖 Hermes | 🔵 DeepSeek Coder | 15 мин |
| 6 | Frontend: LoginView + Pinia auth store + api client | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |

### Этап 3: Клиенты (задачи 7-9)

| # | Задача | Агент | Модель | Время |
|---|---|---|---|---|
| 7 | Backend: Clients CRUD + статусы | 🤖 Hermes | 🔵 DeepSeek Coder | 25 мин |
| 8 | Backend: Deals + Payments + Commissions | 🤖 Hermes | 🔵 DeepSeek Coder | 30 мин |
| 9 | 🟠 **Cloud Code проверяет финансовую логику** | 🧠 Cloud Code | 🟠 Claude Opus 4.8 | 15 мин |

### Этап 4: Frontend (задачи 10-16)

| # | Задача | Агент | Модель | Время |
|---|---|---|---|---|
| 10 | Frontend: AppLayout + Sidebar + роутинг по ролям | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |
| 11 | Frontend: Страница админа (Users + Roles) | 🤖 Hermes | 🔵 DeepSeek Coder | 25 мин |
| 12 | Frontend: Страница менеджера (LeadsList, NewLead) | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |
| 13 | Frontend: Страница замерщика (MyClients, Measurements) | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |
| 14 | Frontend: Страница изготовителя (InProduction, Docs) | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |
| 15 | Frontend: ClientDetail (карточка, документы, оплаты) | 🤖 Hermes | 🔵 DeepSeek Coder | 25 мин |
| 16 | Frontend: KanbanBoard (drag-n-drop по статусам) | 🤖 Hermes | 🔵 DeepSeek Coder | 25 мин |

### Этап 5: Документы (задачи 17-18)

| # | Задача | Агент | Модель | Время |
|---|---|---|---|---|
| 17 | Backend: Upload файлов + Document CRUD | 🤖 Hermes | 🔵 DeepSeek Coder | 20 мин |
| 18 | Frontend: FileUpload + список документов | 🤖 Hermes | 🔵 DeepSeek Coder | 15 мин |

### Этап 6: Контроль качества (задачи 19-21)

| # | Задача | Агент | Модель | Время |
|---|---|---|---|---|
| 19 | 🟡 **Проверка кода: тестирование API эндпоинтов** | 🤖 Hermes | 🟢 DeepSeek Chat | 15 мин |
| 20 | 🟡 **Проверка UI на мобильных размерах** | 🤖 Hermes | 🟢 DeepSeek Chat | 15 мин |
| 21 | 🔴 **Флагманская проверка: вся система целиком** | 🧠 Cloud Code | 🔴 Claude Opus 4.7-fast | 20 мин |

---

## ⏱ ИТОГО ПО ПЛАНУ

**Всего задач:** 21  
**Расчётное время:** ~7-8 часов чистого кода  
**Cloud Code подключается:** 2 раза (задачи 9 и 21)  
**Флагман:** 1 раз (задача 21 — финальная верификация)

---

Утверждаешь план? Или нужны правки?
