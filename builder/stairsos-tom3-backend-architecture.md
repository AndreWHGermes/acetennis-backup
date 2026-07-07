# Backend Architecture Specification
## StairsOS MVP — Том 3

**Версия:** 1.0  
**Проект:** StairsOS MVP  

---

## 1. Назначение Backend

Backend является центральной частью системы. Отвечает исключительно за бизнес-логику. Не содержит интерфейса пользователя.

Предоставляет REST API для:
- Telegram Bot
- Web Admin
- будущего Mobile Client
- будущих интеграций

**Backend — единственный компонент, который имеет право работать с PostgreSQL.** Никакой другой сервис не должен обращаться к БД напрямую.

---

## 2. Архитектура

Clean Architecture:

```
Request → Router → Controller → Service → Repository → PostgreSQL
```

Контроллеры максимально тонкие. Вся логика — в сервисах.

---

## 3. Структура проекта

```
backend/
  app/
    api/          # Роутеры и контроллеры
    core/         # Конфиг, security, exceptions
    database/     # Сессии, подключение
    models/       # SQLAlchemy модели
    repositories/ # Слой доступа к данным
    schemas/      # Pydantic v2 схемы
    services/     # Бизнес-логика
    middlewares/  # Logger, JWT, Role, Error Handler, Rate Limit
    tasks/        # APScheduler задачи
    utils/        # Хелперы
  tests/
```

---

## 4. Основные сервисы

| Сервис | Ответственность |
|---|---|
| **AuthService** | JWT (access 15min + refresh 30d), bcrypt, проверка ролей |
| **UserService** | Пользователи, роли, права, активация/деактивация |
| **ClientService** | Создание/редактирование/поиск/архив клиентов |
| **LeadService** | Заявки: создание, статусы, назначение, история |
| **MeasurementService** | Замеры: дата, фото, чертежи, комментарии, проверка полноты |
| **ProductionService** | Производство: этапы, контроль сроков, загрузка исполнителей |
| **FinanceService** | Доходы, расходы, предоплата, финал, прибыль, комиссия, экспорт |
| **DocumentService** | PDF, фото, акты, договоры, чертежи, версионирование |
| **NotificationService** | Telegram (email/push — будущее), очередь, повторная отправка |
| **SettingsService** | Настройки, параметры, шаблоны, справочники |
| **AuditService** | История изменений: кто, когда, что, IP, User Agent |

---

## 5. Repository Layer

Каждая сущность — собственный Repository. Никакой бизнес-логики. Только SQL.

---

## 6. Business Rules (примеры)

- Нельзя начать производство, если нет замера
- Нельзя закрыть заказ, если нет акта выполненных работ
- Нельзя удалить клиента, если есть активные заказы
- Нельзя изменить стоимость после подписания договора без новой версии сметы

---

## 7. REST API

Префикс: `/api/v1`

Единый формат ответа:

```json
// Успех
{"success": true, "data": {}}

// Ошибка
{"success": false, "error": {"code": "LEAD_NOT_FOUND", "message": "Lead not found"}}
```

HTTP коды: 200, 201, 400, 401, 403, 404, 409, 422, 500

---

## 8. Middleware

Request Logger → JWT Authentication → Role Check → Error Handler → Rate Limit → Request ID

---

## 9. Логирование

Логируется абсолютно всё: вход, создание заявки, изменение стоимости, удаление документа, смена статуса, ошибки API/PostgreSQL/Telegram.

---

## 10. Scheduler (APScheduler)

| Интервал | Задача |
|---|---|
| Каждые 5 мин | Проверка просроченных заявок |
| Каждый час | Проверка резервных копий |
| Каждый день | Backup |
| Каждую ночь | Оптимизация PostgreSQL |

## 11. Background Tasks (Redis очереди)

`notifications`, `documents`, `reports`, `telegram`, `backup`

## 12. Валидация (Pydantic v2)

- Все входящие данные валидируются
- Пустые строки запрещены
- Телефон → единый формат
- Email проверяется
- UUID проверяется
- Пользователь никогда не получает Python Exception

## 13. Файлы

Backend не хранит файлы. Только: Document ID, Storage Key, Version, Metadata.  
Файл — только в MinIO.

## 14. Event Log

Любое изменение создаёт запись: LeadCreated, LeadUpdated, LeadDeleted, MeasurementCreated, ProductionStarted, DocumentUploaded, FinanceUpdated и т.д.

## 15. Производительность

До 100 одновременно работающих пользователей, до 50 000 заказов, до 1 млн записей Event Log — без изменения архитектуры.

## 16. Безопасность

Только ORM (SQL injection невозможен). CSRF, JWT, Rate Limit, HTTPS, bcrypt, запрет прямого доступа к MinIO.

## 17. Definition of Done

- [ ] Все REST API работают
- [ ] Все тесты проходят
- [ ] Docker запускается одной командой
- [ ] Telegram подключается
- [ ] PostgreSQL проходит миграции
- [ ] Backup работает
- [ ] Event Log сохраняет все действия
- [ ] Health Check возвращает статус OK
