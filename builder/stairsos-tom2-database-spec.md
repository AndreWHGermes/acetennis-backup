# Том 2. Проектирование базы данных (черновик v1)

## Назначение
Документ определяет структуру БД MVP.

## Домены
- Core
- CRM
- Production
- Finance
- Documents
- Notifications
- Audit
- System

## Таблицы
### users
id UUID PK
role
full_name
phone
telegram_id
is_active
created_at
updated_at

### clients
id UUID PK
full_name
phone
email
address
comment

### leads
id UUID PK
client_id FK
partner_id FK
status
priority
created_at

### measurements
id UUID PK
lead_id FK
surveyor_id FK
visit_date
result
photos_count

### orders
id UUID PK
lead_id FK
number
stage
planned_date
deadline
completed_at

### finances
id UUID PK
order_id FK
income
expenses
profit

### documents
id UUID PK
order_id FK
type
filename
storage_key
version

### event_log
id UUID PK
entity
entity_id
event
user_id
created_at

## Правила
- UUID для всех PK.
- FK обязательны.
- Soft delete.
- Audit для всех изменений.
- Индексы по статусам, датам, FK.
- Хранение файлов в MinIO, в БД только метаданные.

## Жизненный цикл заказа
NEW->MEASUREMENT->CALCULATION->APPROVED->PRODUCTION->INSTALLATION->CLOSED

## Следующие главы
21_TABLES.md
22_RELATIONS.md
23_INDEXES.md
24_SQL_SCHEMA.md
25_MIGRATIONS.md
