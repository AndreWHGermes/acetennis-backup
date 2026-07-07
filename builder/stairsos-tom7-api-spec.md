# StairsOS MVP — Том 7. API & OPENAPI SPECIFICATION

**Версия:** 1.0  
**Статус:** Draft / Pre-Approval  

---

## 1. Назначение

Полная спецификация REST API системы. После утверждения — основа для:
- генерации клиента Telegram-бота
- генерации клиента Web Admin
- OpenAPI (Swagger) документации
- автоматических тестов

**Принцип:** API строится вокруг бизнес-доменов (DDD-lite), а не CRUD над таблицами.

---

## 2. Общие правила

### 2.1. Префикс

```
/api/v1/
```

### 2.2. Формат ответа

```json
// Успех
{
  "success": true,
  "data": { ... }
}

// Список
{
  "success": true,
  "data": [...],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 145,
    "total_pages": 8
  }
}

// Ошибка
{
  "success": false,
  "error": {
    "code": "LEAD_NOT_FOUND",
    "message": "Lead not found",
    "details": null
  }
}
```

### 2.3. HTTP коды

| Код | Когда |
|---|---|
| 200 | Успешный GET/PATCH |
| 201 | Успешный POST (создание) |
| 204 | Успешный DELETE |
| 400 | Bad Request (валидация) |
| 401 | Unauthorized (JWT отсутствует/истёк) |
| 403 | Forbidden (роль не имеет доступа) |
| 404 | Not Found |
| 409 | Conflict (нарушение business rule) |
| 422 | Validation Error (Pydantic) |
| 500 | Internal Server Error |

### 2.4. Авторизация

**Header:**
```
Authorization: Bearer <access_token>
```

**Access Token:** JWT, 15 минут  
**Refresh Token:** 30 дней  
**Пароли:** bcrypt

### 2.5. Роли доступа

| Роль | Тег |
|---|---|
| Администратор | `admin` |
| Менеджер (выездной) | `manager` |
| Исполнитель (производство + монтаж) | `contractor` |
| Партнёр | `partner` |

---

## 3. Эндпоинты по доменам

### 3.1. Health & System

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/health` | public | Health check |
| GET | `/api/v1/version` | public | Версия системы |
| GET | `/api/v1/health/ready` | public | Readiness (все сервисы) |

**GET /api/v1/health → 200**
```json
{
  "success": true,
  "data": {
    "status": "ok",
    "version": "1.0.0",
    "uptime": 1234567,
    "checks": {
      "postgresql": "ok",
      "redis": "ok",
      "minio": "ok",
      "telegram_bot": "ok"
    }
  }
}
```

---

### 3.2. Auth

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| POST | `/api/v1/auth/login` | public | Вход (получить JWT) |
| POST | `/api/v1/auth/refresh` | public | Обновить токен |
| POST | `/api/v1/auth/logout` | any | Выход |
| GET | `/api/v1/auth/me` | any | Текущий пользователь |

**POST /api/v1/auth/login**
```json
// Request
{
  "telegram_id": "123456789",
  "password": "***"
}

// Response 200
{
  "success": true,
  "data": {
    "access_token": "eyJ...",
    "refresh_token": "eyJ...",
    "expires_in": 900,
    "user": {
      "id": "uuid",
      "full_name": "Андрей Вишня",
      "role": "admin",
      "telegram_id": "123456789"
    }
  }
}
```

---

### 3.3. Users (администрирование)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/users` | admin | Список пользователей |
| POST | `/api/v1/users` | admin | Создать пользователя |
| GET | `/api/v1/users/{id}` | admin | Карточка пользователя |
| PATCH | `/api/v1/users/{id}` | admin | Редактировать |
| DELETE | `/api/v1/users/{id}` | admin | Деактивировать |
| POST | `/api/v1/users/{id}/activate` | admin | Активировать |
| PATCH | `/api/v1/users/{id}/role` | admin | Сменить роль |

**POST /api/v1/users**
```json
// Request
{
  "full_name": "Ирина Петрова",
  "role": "manager",
  "phone": "+7-921-111-22-33",
  "telegram_id": "987654321"
}

// Response 201
{
  "success": true,
  "data": {
    "id": "uuid",
    "full_name": "Ирина Петрова",
    "role": "manager",
    "phone": "+7-921-111-22-33",
    "telegram_id": "987654321",
    "is_active": true,
    "created_at": "2026-07-06T12:00:00Z"
  }
}
```

---

### 3.4. Clients

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/clients` | admin, manager | Список клиентов (с поиском) |
| POST | `/api/v1/clients` | admin, manager | Создать клиента |
| GET | `/api/v1/clients/{id}` | admin, manager | Карточка клиента |
| PATCH | `/api/v1/clients/{id}` | admin, manager | Редактировать |
| DELETE | `/api/v1/clients/{id}` | admin | Удалить (мягкое) |
| GET | `/api/v1/clients/{id}/history` | admin | История клиента |

**POST /api/v1/clients**
```json
// Request
{
  "full_name": "Иван Иванов",
  "phone": "+7-921-333-44-55",
  "email": "ivan@example.com",
  "address": "СПб, ул. Ленина, д.10, кв.5",
  "comment": "Позвонить после 18:00"
}

// Response 201 — полный объект клиента
```

**GET /api/v1/clients?search=Иван&page=1&page_size=20**
```json
{
  "success": true,
  "data": [...],
  "pagination": {"page": 1, "page_size": 20, "total": 3, "total_pages": 1}
}
```

---

### 3.5. Leads (заявки)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/leads` | admin, manager, partner | Список заявок (фильтр по роли) |
| POST | `/api/v1/leads` | admin, manager, partner | Создать заявку |
| GET | `/api/v1/leads/{id}` | admin, manager, partner | Карточка заявки |
| PATCH | `/api/v1/leads/{id}` | admin, manager | Редактировать |
| DELETE | `/api/v1/leads/{id}` | admin | Удалить (архив) |
| PATCH | `/api/v1/leads/{id}/status` | admin, manager | Сменить статус |

**POST /api/v1/leads**
```json
// Request
{
  "client_id": "uuid",
  "partner_id": "uuid | null",
  "description": "Лестница П-образная, дуб",
  "priority": "normal"
}

// Response 201
{
  "success": true,
  "data": {
    "id": "uuid",
    "number": 105,
    "client": { "id": "uuid", "full_name": "Иван Иванов" },
    "status": "new",
    "priority": "normal",
    "created_at": "2026-07-06T12:00:00Z"
  }
}
```

**PATCH /api/v1/leads/{id}/status**
```json
// Request
{
  "status": "measurement_scheduled"
}

// Response 200
{
  "success": true,
  "data": {
    "id": "uuid",
    "number": 105,
    "status": "measurement_scheduled",
    "previous_status": "new",
    "changed_by": "uuid",
    "changed_at": "2026-07-06T12:05:00Z"
  }
}
```

---

### 3.6. Measurements (замеры — выполняет менеджер)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/measurements` | admin, manager | Список замеров |
| POST | `/api/v1/measurements` | admin, manager | Назначить замер |
| GET | `/api/v1/measurements/{id}` | admin, manager | Карточка замера |
| PATCH | `/api/v1/measurements/{id}` | manager | Заполнить результаты |
| POST | `/api/v1/measurements/{id}/photos` | manager | Загрузить фото |
| POST | `/api/v1/measurements/{id}/complete` | manager | Завершить замер |

**POST /api/v1/measurements**
```json
// Request
{
  "lead_id": "uuid",
  "manager_id": "uuid",
  "scheduled_date": "2026-07-08T10:00:00Z",
  "address": "СПб, ул. Ленина, д.10"
}
```

**PATCH /api/v1/measurements/{id}**
```json
// Request (manager fills after visit)
{
  "result": "all_ok",
  "width_mm": 1200,
  "height_mm": 2800,
  "depth_mm": 250,
  "stair_type": "p-shaped",
  "material": "oak",
  "comment": "Проём стандартный, нужны перила"
}
```

**POST /api/v1/measurements/{id}/photos**
```json
// Multipart form-data
// files[]: (binary) до 20 файлов
```

---

### 3.7. Orders (заказы)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/orders` | admin, production, installation | Список заказов |
| POST | `/api/v1/orders` | admin | Создать заказ из заявки |
| GET | `/api/v1/orders/{id}` | admin, production, installation | Карточка заказа |
| PATCH | `/api/v1/orders/{id}` | admin | Редактировать |
| PATCH | `/api/v1/orders/{id}/stage` | admin, production, installation | Сменить этап |
| POST | `/api/v1/installations` | admin, manager | Создать запись о монтаже |
| PATCH | `/api/v1/installations/{id}/schedule` | admin, contractor | Назначить дату |
| PATCH | `/api/v1/installations/{id}/confirm` | admin, manager | Подтвердить дату с клиентом |
| POST | `/api/v1/installations/{id}/photos` | contractor | Фото монтажа |
| PATCH | `/api/v1/installations/{id}/complete` | contractor | Завершить монтаж |
| GET | `/api/v1/installations/upcoming` | admin, manager, contractor | Монтажи на сегодня/неделю |
| POST | `/api/v1/orders/{id}/close` | admin | Закрыть заказ |

**POST /api/v1/orders** (создание заказа из заявки)
```json
// Request
{
  "lead_id": "uuid",
  "contractor_id": "uuid",
  "deadline": "2026-08-01",
  "total_price": 150000.00,
  "contractor_price": 105000.00,
  "commission_percent": 10.00
}
```

**PATCH /api/v1/orders/{id}/stage**
```json
// Request
{
  "stage": "production",
  "comment": "Закупка материалов завершена"
}
```

---

### 3.8. Finances

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/finances` | admin | Финансовая сводка |
| GET | `/api/v1/finances/orders/{order_id}` | admin | Финансы заказа |
| POST | `/api/v1/finances/orders/{order_id}/income` | admin, manager | Зафиксировать доход |
| POST | `/api/v1/finances/orders/{order_id}/expense` | admin, contractor | Добавить расход |
| GET | `/api/v1/finances/summary` | admin | Итоговая сводка |

### 3.9. Contractor Accounting (внутренняя бухгалтерия исполнителя)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/contractor/accounting` | contractor | Сводка по всем заказам |
| GET | `/api/v1/contractor/accounting/{order_id}` | contractor | Бухгалтерия по заказу |
| PUT | `/api/v1/contractor/accounting/{order_id}/materials` | contractor | Зафиксировать стоимость материалов |
| PUT | `/api/v1/contractor/accounting/{order_id}/installation` | contractor | Зафиксировать стоимость монтажа |
| PUT | `/api/v1/contractor/accounting/{order_id}/expenses` | contractor | Добавить прочие расходы |
| GET | `/api/v1/contractor/dashboard` | contractor | Дашборд (маржа, диаграммы) |

### 3.10. Payments (платежи от клиента)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| POST | `/api/v1/payments` | admin, manager | Зарегистрировать платеж |
| GET | `/api/v1/payments/order/{order_id}` | admin, manager, contractor | Платежи по заказу |
| POST | `/api/v1/payments/{id}/receipt` | admin, manager, contractor | Загрузить подписанную расписку |
| POST | `/api/v1/payments/cash-receipt` | admin, manager, contractor | Зарегистрировать получение наличных + расписка |

### 3.11. Additional Agreements (допсоглашения)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| POST | `/api/v1/additional-agreements` | admin, manager | Создать ДС |
| GET | `/api/v1/additional-agreements/{id}` | admin, manager, contractor | Карточка ДС |
| GET | `/api/v1/additional-agreements/order/{order_id}` | admin, manager, contractor | Список ДС по заказу |
| PATCH | `/api/v1/additional-agreements/{id}/sign` | admin, manager | Подписать ДС |
| PATCH | `/api/v1/additional-agreements/{id}/status` | admin, manager | Сменить статус ДС |

### 3.12. Contractor Settings

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/contractor/settings` | contractor | Мои настройки |
| GET | `/api/v1/contractor/settings/{id}` | admin | Настройки исполнителя |
| PUT | `/api/v1/contractor/settings/{id}` | admin | Редактировать настройки |
| PUT | `/api/v1/contractor/settings/{id}/installation-duration` | admin | Длительность монтажа |

### 3.13. Commission Rates (процентные ставки)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/commission-rates` | admin | Список ставок |
| PUT | `/api/v1/commission-rates/manager/{user_id}` | admin | Ставка менеджера |
| PUT | `/api/v1/commission-rates/system` | admin | Ставка системы |
| GET | `/api/v1/commission-rates/active` | admin | Текущие активные ставки |

### 3.14. Refunds (возвраты и неустойки)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/refunds/order/{order_id}` | admin | Список возвратов по заказу |
| POST | `/api/v1/refunds` | admin, manager | Создать возврат (расчёт суммы по статусу) |
| GET | `/api/v1/refunds/{id}` | admin | Карточка возврата |
| PATCH | `/api/v1/refunds/{id}` | admin | Подтвердить/исполнить возврат |
| POST | `/api/v1/refunds/{id}/penalty` | admin | Применить неустойку к исполнителю |

### 3.15. Documents

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/documents` | admin, manager | Список документов |
| POST | `/api/v1/documents/upload` | admin, manager, contractor | Загрузить файл |
| GET | `/api/v1/documents/{id}` | admin, manager | Скачать файл |
| DELETE | `/api/v1/documents/{id}` | admin | Удалить |
| POST | `/api/v1/documents/generate/contract/{order_id}` | admin | Сгенерировать договор PDF |
| POST | `/api/v1/documents/generate/act/{order_id}` | admin | Сгенерировать акт PDF |
| POST | `/api/v1/documents/generate/estimate/{order_id}` | admin | Сгенерировать смету PDF |

**POST /api/v1/documents/upload**
```
Multipart form-data:
  file: (binary)
  entity_type: "order" | "lead" | "measurement"
  entity_id: "uuid"
  document_type: "photo" | "contract" | "estimate" | "act" | "check"
```

---

### 3.15. Telegram (маршрутизация)

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| POST | `/api/v1/telegram/webhook` | public (TG secret) | Приём update от Telegram |
| POST | `/api/v1/telegram/callback` | public (TG secret) | Обработка inline callback |
| POST | `/api/v1/telegram/send` | admin, system | Отправить сообщение |

**POST /api/v1/telegram/webhook**
```json
// Принимает стандартный Telegram Update объект
// Backend определяет chat_id → topic_id → lead_id через telegram_mapping
// Если mapping нет — создаёт новую заявку
```

**POST /api/v1/telegram/callback**
```json
// Request (системный)
{
  "chat_id": "-1001234567890",
  "topic_id": "12345",
  "callback_data": "lead_assign|uuid-ord-001",
  "telegram_user_id": "987654321"
}
```

---

### 3.16. Notifications

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/notifications` | admin | История уведомлений |
| POST | `/api/v1/notifications/send` | admin, system | Отправить уведомление |
| POST | `/api/v1/notifications/broadcast` | admin | Массовая рассылка |

---

### 3.17. Audit / Event Log

| Метод | Путь | Роль | Описание |
|---|---|---|---|
| GET | `/api/v1/audit` | admin | Лента событий |
| GET | `/api/v1/audit/entity/{type}/{id}` | admin | События по сущности |

**GET /api/v1/audit?entity=lead&entity_id=uuid&page=1&page_size=50**
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "event": "lead_created",
      "entity_type": "lead",
      "entity_id": "uuid",
      "user_id": "uuid",
      "old_value": null,
      "new_value": { "status": "new", "number": 105 },
      "created_at": "2026-07-06T12:00:00Z"
    },
    {
      "id": "uuid",
      "event": "lead_status_changed",
      "entity_type": "lead",
      "entity_id": "uuid",
      "user_id": "uuid",
      "old_value": { "status": "new" },
      "new_value": { "status": "measurement_scheduled" },
      "created_at": "2026-07-06T12:05:00Z"
    }
  ],
  "pagination": { "page": 1, "page_size": 50, "total": 2, "total_pages": 1 }
}
```

---

## 4. Telegram Callback Data (для Inline Keyboard)

Все callback data: `action|entity_type|entity_id`

| Callback | Роль | Описание |
|---|---|---|
| `lead_open\|uuid` | Все | Открыть карточку заявки |
| `lead_assign_manager\|uuid` | Админ | Назначить менеджера |
| `lead_assign_contractor\|uuid` | Админ | Назначить исполнителя |
| `lead_close\|uuid` | Админ | Закрыть заявку |
| `measurement_start\|uuid` | Менеджер | Начать замер |
| `measurement_photo\|uuid` | Менеджер | Загрузить фото замера |
| `measurement_done\|uuid` | Менеджер | Завершить замер |
| `production_start\|uuid` | Исполнитель | Начать производство |
| `production_photo\|uuid` | Исполнитель | Фото процесса |
| `production_done\|uuid` | Исполнитель | Завершить производство |
| `installation_schedule\|uuid` | Исполнитель/Админ | Назначить дату монтажа |
| `installation_confirm\|uuid` | Менеджер/Админ | Согласовать дату с клиентом |
| `installation_photo\|uuid` | Исполнитель | Фото монтажа |
| `installation_done\|uuid` | Исполнитель | Завершить монтаж |
| `order_close\|uuid` | Админ | Закрыть заказ |
| `finance_add_expense\|uuid` | Исполнитель | Добавить расход |
| `finance_add_material\|uuid` | Исполнитель | Добавить материал |
| `finance_add_installation\|uuid` | Исполнитель | Зафиксировать стоимость монтажа |
| `contractor_dashboard\|uuid` | Исполнитель | Открыть дашборд маржи |
| `payment_register\|uuid` | Менеджер/Админ | Зарегистрировать платеж |
| `payment_receipt\|uuid` | Все | Загрузить расписку |
| `additional_agreement\|uuid` | Монтажник/Менеджер | Создать допсоглашение |
| `document_upload\|uuid` | Все | Добавить документ |
| `document_generate_contract\|uuid` | Админ | Сгенерировать договор |
| `document_generate_act\|uuid` | Админ | Сгенерировать акт |

---

## 5. Business Rules (проверяются сервисами)

| Правило | Где | HTTP |
|---|---|---|
| Нельзя создать заказ без замера | OrderService.create() | 409 |
| Нельзя закрыть заказ без акта | OrderService.close() | 409 |
| Нельзя удалить клиента с активными заказами | ClientService.delete() | 409 |
| Нельзя изменить стоимость после договора | FinanceService.update() | 409 |
| Партнёр видит только свои заявки | LeadService.list() | Фильтр по partner_id |
| Замерщик видит только свои замеры | MeasurementService.list() | Фильтр по manager_id |

---

## 6. Статусы заявки/заказа (статус-машина)

```
NEW → MANAGER_ASSIGNED → MEASUREMENT_SCHEDULED → MEASUREMENT_DONE → 
→ CALCULATION → APPROVED → PRODUCTION → INSTALLATION_SCHEDULED →
→ INSTALLATION_DONE → CLOSED
```

| Статус | Возможные переходы |
|---|---|
| `new` | manager_assigned, cancelled |
| `manager_assigned` | measurement_scheduled, cancelled |
| `measurement_scheduled` | measurement_done, cancelled |
| `measurement_done` | calculation, cancelled |
| `calculation` | approved, cancelled |
| `approved` | production, cancelled |
| `production` | installation_scheduled, rework |
| `installation_scheduled` | installation_done, rework |
| `installation_done` | closed, rework |
| `closed` | — (терминальный) |
| `cancelled` | — (терминальный) |
| `rework` | production, installation_scheduled |

### Дополнительные (специальные) статусы
| `refused` | Отказ клиента |
| `frozen` | Заморозка (клиент может вернуться) |
| `transferred` | Передача другому исполнителю |

---

## 7. Ошибки (стандартный каталог)

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "details": null
  }
}
```

| Код | HTTP | Когда |
|---|---|---|
| `VALIDATION_ERROR` | 422 | Pydantic валидация не прошла |
| `UNAUTHORIZED` | 401 | Нет JWT или истёк |
| `FORBIDDEN` | 403 | Роль не имеет доступа |
| `NOT_FOUND` | 404 | Сущность не найдена |
| `CONFLICT` | 409 | Нарушение business rule |
| `LEAD_NOT_FOUND` | 404 | Заявка не найдена |
| `ORDER_NOT_FOUND` | 404 | Заказ не найдён |
| `CLIENT_NOT_FOUND` | 404 | Клиент не найден |
| `USER_NOT_FOUND` | 404 | Пользователь не найден |
| `MEASUREMENT_REQUIRED` | 409 | Нет замера перед заказом |
| `ACT_REQUIRED` | 409 | Нет акта перед закрытием |
| `CLIENT_HAS_ORDERS` | 409 | Нельзя удалить клиента с заказами |
| `STATUS_TRANSITION_INVALID` | 409 | Нельзя перейти в этот статус |
| `DUPLICATE_ACTION` | 409 | Идемпотентность — действие уже выполнено |
| `REFUND_EXCEEDS_ORDER` | 409 | Сумма возврата превышает сумму заказа |
| `REFUND_STATUS_INVALID` | 409 | Возврат невозможен на текущем статусе заказа |
| `FILE_TOO_LARGE` | 422 | Файл превышает 50 МБ |
| `INVALID_FILE_TYPE` | 422 | Недопустимый тип файла |
| `INTERNAL_ERROR` | 500 | Непредвиденная ошибка |

---

## 8. Types / Schemas (Pydantic)

### UUID
```python
# Все UUID в формате: "550e8400-e29b-41d4-a716-446655440000"
```

### ClientCreate
```python
full_name: str          # 2-150 символов, не пусто
phone: str              # Приводится к +7-XXX-XXX-XX-XX
email: EmailStr | None  # Опционально, валидация
address: str | None     # Опционально
comment: str | None     # Опционально, до 1000 символов
```

### LeadCreate
```python
client_id: UUID
partner_id: UUID | None
description: str        # Описание лестницы, 10-2000 символов
priority: Literal["low", "normal", "high"] = "normal"
```

### MeasurementResult
```python
width_mm: int           # 500-5000
height_mm: int          # 1000-6000
depth_mm: int           # 100-500
stair_type: Literal["straight", "l-shaped", "u-shaped", "winder", "spiral", "p-shaped"]
material: Literal["oak", "ash", "beech", "pine", "metal", "glass", "combined"]
comment: str | None     # До 2000 символов
result: Literal["all_ok", "issues", "impossible"]
```

### OrderCreate
```python
lead_id: UUID
contractor_id: UUID
deadline: date
total_price: Decimal     # > 0, до 15 знаков, 2 знака после запятой
contractor_price: Decimal  # > 0, < total_price
commission_percent: Decimal  # 0-100
```

### FinanceIncome
```python
type: Literal["prepayment", "final_payment", "additional", "commission"]
amount: Decimal         # > 0
comment: str | None
```

### FinanceExpense
```python
category: Literal["materials", "work", "delivery", "installation", "other"]
name: str              # 3-200 символов
quantity: Decimal      # > 0
unit_price: Decimal     # > 0
total: Decimal          # quantity * unit_price (авто или вручную)
comment: str | None
```

### Pagination
```python
page: int = 1           # >= 1
page_size: int = 20     # 1-100
```

---

## 9. Webhook Telegram

Telegram Bot → Backend:

```
POST /api/v1/telegram/webhook
Content-Type: application/json
X-Telegram-Secret: <shared_secret>
```

**Алгоритм обработки:**
1. Проверить X-Telegram-Secret
2. Извлечь chat_id, topic_id (если есть), message, from.id
3. Определить роль пользователя по supergroup_id → users
4. Найти mapping: telegram_mapping WHERE supergroup_id AND topic_id
5. Если mapping найден:
   - Определить сущность (lead/order)
   - Если message.text — проверить на FSM-диалог
   - Если photo — загрузить в MinIO, записать в documents
6. Если mapping НЕ найден:
   - Создать новый lead + client
   - Создать запись в telegram_mapping
   - Отправить приветственное сообщение
7. Вернуть 200 OK (Telegram требует подтверждения)

---

## 10. Квоты и Rate Limiting

| Лимит | Значение |
|---|---|
| Запросов в минуту (общий) | 1000 |
| Запросов в минуту (на пользователя) | 60 |
| Загрузок файлов в час | 100 |
| Созданий заявок в минуту | 30 |

Ответ при превышении:
```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Too many requests. Try again in 30 seconds."
  }
}
```
HTTP 429.

---

## 11. Идемпотентность

**Idempotency-Key header** (опционально для критических операций):
```
POST /api/v1/orders/{id}/close
Idempotency-Key: <uuid-v4>
```

- Ключ хранится в Redis 24 часа
- Повторный запрос с тем же ключом возвращает результат первого выполнения
- Без ключа — стандартная обработка (с проверкой статуса в сервисе)

---

## 12. Definition of Done (API)

- [ ] Все 35+ эндпоинтов документированы
- [ ] OpenAPI spec сгенерирована (Swagger UI)
- [ ] Все ответы в едином JSON формате
- [ ] Все ошибки из каталога реализованы
- [ ] Rate limiting работает
- [ ] Idempotency-Key работает для критических операций
- [ ] Telegram webhook обрабатывает стандартные Update объекты
- [ ] Callback data соответствует спецификации
- [ ] Pydantic модели экспортированы для генерации клиента
- [ ] API response < 300ms (p95)
