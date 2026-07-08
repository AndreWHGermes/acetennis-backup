# Тело в балансе — Том 2. BACKEND АРХИТЕКТУРА И API

**Версия:** 1.0
**Статус:** Draft
**Дата:** 7 июля 2026

---

## 1. СТРУКТУРА ПРОЕКТА

```
/opt/data/builder/
├── server.py              # FastAPI-приложение (весь бэкенд)
├── booking.db             # SQLite (создаётся автоматически)
├── settings.json          # Настройки клуба (оборудование, часы, абонементы)
└── tele-v-balance/        # Статические файлы (фронтенд)
    ├── index.html          # Единая точка входа (логика по номеру)
    ├── style.css           # Дизайн
    ├── app.js              # Общий JS (маршрутизация по номеру)
    ├── admin/              # Страницы админ-панели
    └── client/             # Страницы клиентского кабинета
```

---

## 2. МОДЕЛИ БД

### users
```sql
CREATE TABLE users (
    id TEXT PRIMARY KEY,                -- UUID
    phone TEXT UNIQUE NOT NULL,          -- Номер телефона
    name TEXT DEFAULT '',                -- Имя клиента
    created_at TEXT DEFAULT (datetime('now')),
    abonement_type TEXT DEFAULT '',      -- Тип текущего абонемента
    abonement_sessions_total INTEGER DEFAULT 0,
    abonement_sessions_left INTEGER DEFAULT 0,
    abonement_start TEXT,                -- Дата начала
    abonement_end TEXT                   -- Дата окончания
);
```

### bookings
```sql
CREATE TABLE bookings (
    id TEXT PRIMARY KEY,                -- UUID
    user_id TEXT,                        -- NULL для пробных без регистрации
    date TEXT NOT NULL,                  -- Дата (YYYY-MM-DD)
    time TEXT NOT NULL,                  -- Время (HH:MM)
    equip_id TEXT NOT NULL,              -- ID оборудования
    equip_name TEXT NOT NULL,            -- Название
    client_name TEXT,                    -- Имя (для пробных)
    client_phone TEXT,                   -- Телефон
    status TEXT DEFAULT 'confirmed',     -- confirmed / cancelled / completed
    is_trial INTEGER DEFAULT 0,          -- 1 = пробное
    created_at TEXT DEFAULT (datetime('now'))
);
```

### abonement_history
```sql
CREATE TABLE abonement_history (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    abonement_type TEXT NOT NULL,
    sessions_total INTEGER NOT NULL,
    sessions_used INTEGER DEFAULT 0,
    start_date TEXT NOT NULL,
    end_date TEXT,
    status TEXT DEFAULT 'active',        -- active / expired / cancelled
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

---

## 3. API ЭНДПОИНТЫ

**Префикс:** `/api/v1`  
**Формат ответа:**
```json
// Успех
{"success": true, "data": {...}}
// Список
{"success": true, "data": [...], "total": N}
// Ошибка
{"success": false, "error": {"code": "ERROR_CODE", "message": "..."}}
```

### 3.1. Auth

| Метод | Путь | Описание | Auth |
|-------|------|----------|------|
| POST | `/api/v1/auth/check` | Проверить номер, вернуть: новый/существующий/админ | Нет |
| POST | `/api/v1/auth/login` | Вход (88888888 + code, или существующий номер) | Нет |
| POST | `/api/v1/auth/register` | Регистрация нового клиента (номер + имя) | Нет |

**POST /auth/check**
```json
// Request: {"phone": "79216303020"}
// Response:
// Новый: {"status": "new"}
// Существующий: {"status": "existing", "user": {"id": "...", "name": "..."}}
// Админ: {"status": "admin"}
```

**POST /auth/login**
```json
// Для админа:
// Request: {"phone": "88888888", "code": "9999"}
// Response: {"token": "jwt...", "role": "admin"}
//
// Для существующего клиента:
// Request: {"phone": "79216303020"}
// Response: {"token": "jwt...", "role": "client", "user": {...}}
```

**POST /auth/register**
```json
// Request: {"phone": "79216303020", "name": "Иван"}
// Response: {"token": "jwt...", "role": "client", "user": {...}}
```

### 3.2. Admin

| Метод | Путь | Описание | Auth |
|-------|------|----------|------|
| GET | `/api/v1/admin/settings` | Получить настройки | Admin |
| POST | `/api/v1/admin/settings` | Сохранить настройки | Admin |
| GET | `/api/v1/admin/clients` | Список клиентов | Admin |
| GET | `/api/v1/admin/clients/{id}` | Карточка клиента + абонемент + история | Admin |
| POST | `/api/v1/admin/clients/{id}/abonement` | Назначить/продлить абонемент | Admin |
| POST | `/api/v1/admin/clients/{id}/decrement` | Списать занятие вручную | Admin |
| GET | `/api/v1/admin/calendar?date=` | Брони на дату (все) | Admin |
| POST | `/api/v1/admin/booking/{id}/cancel` | Отменить бронь | Admin |
| POST | `/api/v1/admin/booking/{id}/complete` | Отметить посещение | Admin |
| GET | `/api/v1/admin/stats` | Статистика | Admin |

### 3.3. Client

| Метод | Путь | Описание | Auth |
|-------|------|----------|------|
| GET | `/api/v1/client/profile` | Профиль + текущий абонемент | Client |
| GET | `/api/v1/client/abonement` | Данные абонемента | Client |
| GET | `/api/v1/client/abonement/history` | История всех абонементов | Client |
| GET | `/api/v1/client/calendar?date=` | Свободные слоты на дату | Client |
| POST | `/api/v1/client/book` | Создать бронь | Client |
| GET | `/api/v1/client/bookings` | Мои брони (предстоящие + прошлые) | Client |
| POST | `/api/v1/client/booking/{id}/cancel` | Отменить свою бронь | Client |

---

## 4. АУТЕНТИФИКАЦИЯ

- **JWT** (HS256, срок 30 дней)
- Secret: `bodybalance-secret-key-2026`
- Header: `Authorization: Bearer <token>`
- Роль в payload: `{"sub": "user_id", "role": "admin|client"}`
- Без refresh-токенов (простота)

---

## 5. ФОРМАТ НАСТРОЕК (settings.json)

```json
{
  "equipment": [
    {"id": "1", "name": "Качель №1"},
    {"id": "2", "name": "Качель №2"}
  ],
  "passes": [
    {"name": "Пробное", "days": 1, "sessions": 1, "price": 0},
    {"name": "4 занятия", "days": 30, "sessions": 4, "price": 6000}
  ],
  "workStart": "09:00",
  "workEnd": "21:00",
  "slotDuration": 60,
  "maxDays": 14,
  "closedDays": [],
  "clubPhone": "+7 931-630-3020",
  "clubAddress": "ул. Типанова 25 к1"
}
```

---

## 6. КОДЫ ОТВЕТА

| Код | Когда |
|-----|-------|
| 200 | Успешный GET/POST |
| 400 | Bad Request (валидация) |
| 401 | Неверный номер/код |
| 403 | Недостаточно прав |
| 404 | Не найдено |
| 409 | Конфликт (слот занят) |
| 500 | Ошибка сервера |

---
