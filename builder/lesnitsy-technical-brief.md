# Технический бриф: CRM для межэтажных лестниц

Версия: 1.0
Дата: 18.06.2026
Тип: Распределённая CRM-система для управления заказами межэтажных лестниц

---

## 1. Общее описание

**Цель:** Создать единую экосистему для управления заказами, объединяющую:
- Администратора (владельца бизнеса)
- Партнёров (источники заявок)
- Замерщиков (выездные инженеры)
- Исполнителей (подрядчики: металл, дерево, стекло, обшивка)
- Бухгалтера (опционально)

**Ключевые принципы:**
- Telegram как интерфейс для быстрого ввода данных (один бот на все супергруппы)
- Веб-сайт как структурированная база знаний (личные кабинеты)
- Единая база данных (PostgreSQL) с таблицей соответствий Telegram ↔ CRM
- Ролевой доступ с маскировкой контактов до согласования цены
- Автоматическая синхронизация с Google Таблицами (финансовый учёт)

---

## 2. Технический стек

| Компонент | Технология | Назначение |
|---|---|---|
| Backend | Python 3.10+ / FastAPI | API Gateway, бизнес-логика |
| База данных | PostgreSQL 15+ | Основное хранилище |
| Кэш/Очереди | Redis | Уведомления, фоновые задачи |
| Файловое хранилище | MinIO / Локальный диск | Фото, PDF, чеки |
| Telegram-бот | aiogram 3.x | Чтение/запись сообщений, парсинг команд |
| Управление аккаунтом | Telethon | Создание/удаление топиков (от имени админа) |
| Google Sheets | gspread | Финансовый учёт (авто-синхронизация) |
| Frontend | React / Vue.js | Личные кабинеты, канбан, Гант |
| Генерация PDF | ReportLab / WeasyPrint | Договоры, акты, сметы |
| Деплой | Docker + Docker Compose + Nginx | Контейнеризация, SSL |

---

## 3. Роли и права доступа

### 3.1. Матрица доступа

| Роль | Контакты клиента | Финансы | Статусы | Файлы | Общение с клиентом |
|---|---|---|---|---|---|
| Админ | Всегда | Всегда | Все | Всегда | Всегда |
| Партнёр | Никогда | Только комиссия | Только свои | Загрузка | Нет |
| Замерщик | Адрес + телефон (для выезда) | Нет | Выезд назначен/выполнен | Фото/замеры | Нет (переадресация) |
| Исполнитель | После согласования цены | Свои расходы | Свои этапы | Чеки/фото | Через систему |
| Бухгалтер | Нет | Все суммы | Только закрытые | Нет | Нет |

### 3.2. Правило маскировки контактов

Исполнитель получает доступ к контактам клиента ТОЛЬКО ПОСЛЕ:
1. Замерщик предоставил полные данные
2. Администратор согласовал цену
3. Исполнитель подтвердил взятие заказа

---

## 4. Структура базы данных

### 4.1. Основные таблицы

```sql
-- Партнёры (источники заявок)
CREATE TABLE partners (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    type VARCHAR(50),               -- metal/wood/glass/covering
    phone VARCHAR(20),
    email VARCHAR(255),
    chat_id VARCHAR(100),           -- Telegram supergroup ID
    default_commission DECIMAL(5,2), -- % комиссии по умолчанию
    status VARCHAR(20)              -- active/blocked
);

-- Исполнители (подрядчики)
CREATE TABLE contractors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    type VARCHAR(50),               -- metal/wood/glass/covering
    phone VARCHAR(20),
    email VARCHAR(255),
    chat_id VARCHAR(100),           -- Telegram supergroup ID
    price_list TEXT,                -- ссылка на прайс-лист
    contract_template TEXT,         -- ссылка на шаблон договора
    status VARCHAR(20)              -- active/blocked
);

-- Замерщики
CREATE TABLE surveyors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    phone VARCHAR(20),
    email VARCHAR(255),
    chat_id VARCHAR(100),           -- Telegram supergroup ID
    telegram_username VARCHAR(100),
    status VARCHAR(20)              -- active/blocked
);

-- Клиенты
CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    phone VARCHAR(20),
    email VARCHAR(255),
    address TEXT,
    geo_point VARCHAR(100),
    telegram_username VARCHAR(100),
    whatsapp VARCHAR(20)
);

-- Заявки
CREATE TABLE leads (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50),             -- avito/site/partner/word_of_mouth
    partner_id INTEGER REFERENCES partners(id),
    contractor_id INTEGER REFERENCES contractors(id),
    surveyor_id INTEGER REFERENCES surveyors(id),
    client_id INTEGER REFERENCES clients(id),
    type VARCHAR(50),               -- metal/wood/glass/covering
    description TEXT,
    status VARCHAR(50),             -- new/qualification/measurement/calculation/...
    assigned_to INTEGER REFERENCES users(id),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP            -- мягкое удаление
);

-- Финансы по заявке
CREATE TABLE finances (
    lead_id INTEGER REFERENCES leads(id),
    total_price DECIMAL(15,2),
    contractor_price DECIMAL(15,2),
    commission_percent DECIMAL(5,2),
    commission_amount DECIMAL(15,2),
    prepaid_amount DECIMAL(15,2),
    final_payment DECIMAL(15,2),
    expenses DECIMAL(15,2),
    profit DECIMAL(15,2),
    status VARCHAR(50)              -- waiting/paid/partially_paid
);

-- Этапы (диаграмма Ганта)
CREATE TABLE stages (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES leads(id),
    name VARCHAR(100),              -- закупка/изготовление/покраска/...
    planned_start DATE,
    planned_end DATE,
    actual_start DATE,
    actual_end DATE,
    status VARCHAR(20),             -- planned/in_progress/completed/overdue
    order_index INTEGER,
    reminder_sent BOOLEAN DEFAULT FALSE,
    reminder_date DATE,
    created_at TIMESTAMP
);

-- Согласованные цены
CREATE TABLE price_list (
    id SERIAL PRIMARY KEY,
    contractor_id INTEGER REFERENCES contractors(id),
    category VARCHAR(50),           -- materials/work/components
    name VARCHAR(255),
    unit VARCHAR(20),               -- м/кг/шт/м²/лист
    price DECIMAL(15,2),
    updated_at TIMESTAMP
);

-- Документы
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES leads(id),
    contractor_id INTEGER REFERENCES contractors(id),
    type VARCHAR(50),               -- contract/estimate/drawing/photo/act/check
    name VARCHAR(255),
    file_path VARCHAR(500),
    file_size INTEGER,
    mime_type VARCHAR(100),
    uploaded_at TIMESTAMP,
    uploaded_by INTEGER REFERENCES users(id),
    is_template BOOLEAN DEFAULT FALSE
);

-- ГЛАВНАЯ ТАБЛИЦА: соответствие Telegram ↔ CRM
CREATE TABLE telegram_mapping (
    id SERIAL PRIMARY KEY,
    supergroup_id VARCHAR(100) NOT NULL,
    topic_id VARCHAR(100) NOT NULL,
    lead_id INTEGER REFERENCES leads(id) NULL,
    client_id INTEGER REFERENCES clients(id) NULL,
    role VARCHAR(50) NOT NULL,        -- partner/surveyor/contractor/admin
    participant_id INTEGER NOT NULL,  -- ID из таблицы роли
    status VARCHAR(20) DEFAULT 'active', -- active/archived/deleted
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE(supergroup_id, topic_id)
);

-- Пользователи системы
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE,
    password_hash VARCHAR(255),
    role VARCHAR(20),               -- admin/partner/contractor/surveyor/accountant
    partner_id INTEGER REFERENCES partners(id),
    contractor_id INTEGER REFERENCES contractors(id),
    surveyor_id INTEGER REFERENCES surveyors(id),
    status VARCHAR(20)              -- active/blocked
);

-- Индексы
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_leads_partner ON leads(partner_id);
CREATE INDEX idx_leads_contractor ON leads(contractor_id);
CREATE INDEX idx_finances_lead ON finances(lead_id);
CREATE INDEX idx_stages_lead ON stages(lead_id);
CREATE INDEX idx_mapping_supergroup ON telegram_mapping(supergroup_id);
CREATE INDEX idx_mapping_topic ON telegram_mapping(topic_id);
CREATE INDEX idx_mapping_lead ON telegram_mapping(lead_id);
```

### 4.2. Триггеры

- Автообновление `updated_at`
- Авторасчёт комиссии при изменении цены

---

## 5. Жизненный цикл заявки

### Статусы (последовательность)

1. **new** — Новая заявка
2. **qualification** — Квалификация (уточнение деталей)
3. **measurement_scheduled** — Назначен замер
4. **measurement_done** — Замер выполнен (данные загружены)
5. **calculation** — Расчёт стоимости (согласование с исполнителем)
6. **price_agreed** — Цена согласована (контакты открыты)
7. **contract_signed** — Договор подписан
8. **prepaid_70** — Предоплата 70% получена
9. **production** — В производстве (этапы: закупка→изготовление→покраска)
10. **quality_control** — Контрольный замер выполнен
11. **shipped** — Отгрузка клиенту
12. **installation** — Монтаж/установка
13. **acceptance_signed** — Акт приёмки подписан
14. **final_payment_20** — Оплата 20% получена
15. **closed** — Закрыт (архив)

### Дополнительные статусы

- **refused** — Отказ клиента (с причиной)
- **frozen** — Заморозка (клиент может вернуться)
- **transferred** — Передача другому исполнителю

---

## 6. Telegram-инфраструктура

### 6.1. Две сущности

**А. Личный аккаунт (администратор)**
- Назначение: создание супергрупп, топиков, добавление/удаление участников
- Технология: Telethon (API ID + API Hash)
- Действует от вашего имени

**Б. Telegram-бот**
- Назначение: чтение/запись сообщений, парсинг команд, синхронизация с CRM
- Технология: aiogram 3.x (токен от @BotFather)
- Один бот на все супергруппы

### 6.2. Структура супергруппы

```
Telegram Supergroup (для каждой роли)
├── [Партнёр_1] - ООО "СтройИнвест"
│   ├── #Заявка_1234_Иванов (топик)
│   └── #Заявка_1235_Петров (топик)
├── [Исполнитель_1] - ООО "МеталлПрофи"
│   ├── #Заявка_1234_Иванов (топик)
│   └── #Заявка_1237_Козлов (топик)
├── [Замерщик_1] - Петров Иван
│   ├── #Заявка_1234_Иванов (топик)
│   └── #Заявка_1238_Смирнов (топик)
└── [Администратор] - Вы
    ├── #Все_заявки (общий поток)
    └── #Уведомления (системные)
```

### 6.3. Команды бота

**Общие:** помощь, заявка, статус [ID], файл [ID] + вложение

**Для замерщика:** данные [ID], фото [ID], готово [ID]

**Для исполнителя:** расход [ID], этап [ID] [название], оплата [ID] [%], финал [ID], вопрос [ID]

**Для администратора:** создать_группу [Имя], удалить_группу [ID], назначить [ID] [@user], комиссия [ID] [%], выплатить [ID], всем [текст], удалить [ID]

### 6.4. Алгоритм обработки сообщения

1. Бот получает сообщение (supergroup_id, topic_id, текст, вложения)
2. Ищет запись в telegram_mapping
3. Если не найдена — создаёт заявку, клиента, запись в mapping
4. Если найдена — получает lead_id, роль, выполняет действие
5. Вложения → файловое хранилище
6. Изменение статуса → уведомления сторонам

---

## 7. Google Tables (финансовый учёт)

### 7.1. Структура (4 листа)

- **Лист 1: ЗАКАЗЫ** — №, клиент, тип, цена, комиссия (%), комиссия (₽), предоплата, фин. оплата, статус
- **Лист 2: РАСХОДЫ ПО ЗАКАЗАМ** — №, дата, наименование, кол-во, цена, сумма, чек
- **Лист 3: ФИНАНСОВЫЙ ИТОГ** — №, доход, расходы, прибыль, комиссия, чистая прибыль
- **Лист 4: КОМИССИИ ПАРТНЁРАМ** — партнёр, заявок, сумма, комиссия, выплачено, долг

### 7.2. Синхронизация

| Событие | Действие |
|---|---|
| Новая заявка | Строка в Лист 1 (статус "Новая") |
| Предоплата получена | Обновляется столбец "Предоплата" |
| Добавлен расход | Строка в Лист 2 |
| Заказ завершён | Статус "Завершён", финальный расчёт Лист 3 |
| Комиссия выплачена | Обновляется "Выплачено" Лист 4 |

---

## 8. Веб-интерфейс

### 8.1. Структура сайта

```
/login                     # Вход
/dashboard                 # Дашборд (ролевой)
/leads                     # Список заявок (с фильтрацией)
/lead/{id}                 # Карточка заявки (ролевой доступ)
/clients                   # Список клиентов (админ)
/partners                  # Управление партнёрами (админ)
/contractors               # Управление исполнителями (админ)
/surveyors                 # Управление замерщиками (админ)
/finances                  # Финансовые отчёты
/reports                   # Отчёты и аналитика
/profile                   # Настройки профиля
```

### 8.2. Вкладки для исполнителя

1. **Главная** — статистика
2. **Новые заявки** — ожидающие согласования
3. **В работе** — активные заявки с канбан-доской
4. **Документы** — документы по заказам + шаблоны
5. **Согласованные цены** — прайс-лист

### 8.3. Карточка клиента (для исполнителя)

- Контакты (после согласования)
- Ссылка на Telegram-топик
- Текущий статус + прогресс-бар
- Диаграмма Ганта (этапы с датами)
- Канбан-доска (перетаскивание)
- Документы (договор, смета, проект, акты, фото)
- Финансы (цена, комиссия, оплаты, расходы, прибыль)
- История действий

---

## 9. Архитектурная схема

```
ВНЕШНИЙ МИР: Сайт | Авито | Партнёры | Сарафан
                     ↓
          CRM СИСТЕМА (ЯДРО)
          API Gateway (FastAPI)
          База данных (PostgreSQL)
          Файловое хранилище (S3/диск)
              ↓        ↓        ↓
        Telegram  |  Google   |  Веб-интерфейс
        (бот +    |  Таблицы  |  (кабинеты)
         аккаунт) |  (финансы)|
```

---

## 10. Этапы разработки

| Этап | Задачи | Срок |
|---|---|---|
| 1 | Telegram-инфраструктура (аккаунт + бот + супергруппы) | 1 неделя |
| 2 | База данных (все таблицы, миграции, триггеры) | 1 неделя |
| 3 | API (FastAPI: эндпоинты для бота, сайта, Google Tables) | 2 недели |
| 4 | Telegram-бот (все команды, парсинг, напоминания) | 2 недели |
| 5 | Веб-кабинет исполнителя (все вкладки) | 3 недели |
| 6 | Карточка клиента (Гант, Канбан, документы, финансы) | 2 недели |
| 7 | Автоматизация (напоминания, синхронизация с Google) | 1 неделя |
| 8 | Тестирование и отладка | 1 неделя |
| **Итого** | | **~13 недель** |

---

## 11. Чек-лист ключевых требований

- [ ] Один Telegram-бот на все супергруппы
- [ ] Таблица telegram_mapping — главная связка Telegram ↔ CRM
- [ ] Роли определяются по supergroup_id (из таблицы users)
- [ ] Маскировка контактов до согласования цены
- [ ] Авто-синхронизация с Google Таблицами (финансы)
- [ ] Канбан-доска (перетаскивание карточек)
- [ ] Диаграмма Ганта (этапы с датами)
- [ ] Автоматические напоминания в Telegram (по этапам Ганта)
- [ ] Генерация документов (договоры, акты, сметы) в PDF
- [ ] Удаление заявки → удаление всех связанных топиков
- [ ] Вкладка "Согласованные цены" для исполнителя
