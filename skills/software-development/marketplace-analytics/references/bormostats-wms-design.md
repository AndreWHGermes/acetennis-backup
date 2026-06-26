# BormoStats WMS Module — Проект складского модуля

## Исходные данные

- **Аналитика:** BormoStats уже запущен на сервере (Docker, ClickHouse, FastAPI, React 19)
- **Планка качества:** SelSup (не покупаем, делаем своё не хуже)
- **Аккаунты:** 4 (2 Ozon + 2 Wildberries)
- **Бизнес:** Продажа лестниц + клубника на маркетплейсах
- **Склад:** Свой склад с адресным хранением

## Архитектура (в стиле BormoStats)

```
ClickHouse (WMS tables)
    │
    ▼
Pydantic Models (models/wms.py, models/wms_sync.py)
    │
    ▼
Service Layer (services/wms_service.py, services/wms_sync_service.py)
    │
    ▼
FastAPI Endpoints (api/v1/wms.py, api/v1/wms_sync.py)
    │
    ▼
React Frontend (pages/Wms.jsx — 9 tabs)
    │
    ▼
Celery Workers (tasks/wms.py — 5 periodic tasks)
```

## ClickHouse — 17 новых таблиц

### Dimension tables (ReplacingMergeTree)

```sql
dim_warehouse — склады
  warehouse_id, organization_id, name, code, address, is_active

dim_location — адресное хранение
  location_id, warehouse_id, organization_id, zone, aisle, rack, shelf, bin, barcode

dim_location_type — типы зон (RECEIVING, STORAGE, PICKING, SHIPPING)

dim_supplier — поставщики
  supplier_id, organization_id, name, inn, contact
```

### Operations tables (MergeTree)

```sql
dim_receiving — приход товара (status: expected → in_progress → completed)
stg_receiving_item — позиции прихода (product_id, expected_qty, accepted_qty, location_id)

wms_task — задания кладовщику
  task_id, warehouse_id, task_type (7 values), priority (1-10),
  status (new → assigned → in_progress → completed → cancelled),
  assignee_id, source_location_id, target_location_id,
  reference_type/reference_id (order/transfer/receiving)

stg_task_item — позиции задания (product_id, qty, from_location, to_location)

wms_label — этикетки (5 types: product/pallet/location/batch/order)
  label_id, label_type, barcode_data, product_id, location_id, format (zpl/pdf/qr)

wms_shipment — отгрузки на МП (status: preparing → ready → in_transit → delivered)
stg_shipment_item — позиции отгрузки

wms_transfer — перемещения между складами
stg_transfer_item — позиции перемещения

wms_inventory — инвентаризации
stg_inventory_item — позиции инвентаризации

mrt_wms_stock_current — MRT текущих остатков (product_id × location_id)
```

## 7 типов заданий кладовщику

| Тип | Enum | Приоритет | Описание |
|-----|------|-----------|----------|
| Сборка | picking | 1 (высокий) | Собрать товары по pick-list |
| Упаковка | packing | 2 | Упаковать собранные товары |
| Отгрузка | shipping | 2 | Передать в FBS отгрузку |
| Приёмка | receiving | 5 | Принять поставку, разместить |
| Перемещение | moving | 5 | Из ячейки А в ячейку Б |
| Перекладка | relocation | 8 | Сменить место хранения |
| Инвентаризация | inventory | 9 (низкий) | Пересчёт ячейки |

## 5 типов этикеток (wms_label)

| Type | Когда | Формат |
|------|-------|--------|
| product | На товар (ШК товара) | QR-код / штрихкод / ZPL |
| pallet | На паллету | QR с содержимым + вес |
| location | На ячейку стеллажа | Текст + ШК ячейки |
| batch | На партию поставки | QR с supplier + date |
| order | На заказ для отгрузки | PDF A6 с адресом + составом |

## API Endpoints (40+)

```
GET/POST/PATCH /api/v1/wms/warehouses
GET/POST/PATCH /api/v1/wms/locations          + bulk-create
GET/POST/PATCH /api/v1/wms/suppliers
GET/POST/PATCH /api/v1/wms/receivings          + items
GET/POST/PATCH /api/v1/wms/tasks               + assign/complete/cancel
GET/POST        /api/v1/wms/labels              + print
GET/POST/PATCH /api/v1/wms/shipments           + items
GET/POST/PATCH /api/v1/wms/transfers
GET/POST/PATCH /api/v1/wms/inventory
GET            /api/v1/wms/stock/current       + by-location, by-product
POST           /api/v1/wms/sync/fetch-orders   + sync-status
```

## Celery Tasks

| Task | Schedule | What it does |
|------|----------|-------------|
| sync_ozon_fbs | every 10 min | Fetch unfulfilled Ozon postings → create picking tasks |
| sync_wb_fbs | every 10 min | Fetch unshipped WB orders → create picking tasks |
| push_shipment | on-demand (webhook) | Mark shipment as shipped on marketplace |
| generate_labels | every 5 min | Batch label gen for completed packings |
| complete_inventory | daily at 23:00 | Auto-close stale inventory sessions |

## React Frontend — 9 вкладок (Wms.jsx)

| Tab | Content |
|-----|---------|
| warehouses | Список складов, карта с адресами |
| receiving | Приходы: ожидаемые → в приёмке → принятые |
| tasks | Задания: Kanban-доска (new/assigned/in_progress/completed) |
| labels | Этикетки: сгенерированные, очередь печати |
| shipments | Отгрузки: preparing → ready → in_transit |
| transfers | Перемещения между складами |
| inventory | Инвентаризации: активные, завершённые |
| stock | Текущие остатки с разбивкой по ячейкам |
| sync | Панель синхронизации Ozon/WB: статус, force sync |

### Компоненты

- LocationPicker — древовидный выбор (склад → ряд → стеллаж → полка → ячейка)
- BarcodeInput — поле с камерой/сканером, валидация
- TaskCard — карточка задания (draggable для Kanban, цвета по типу)
- LabelPreview — предпросмотр PDF/QR перед печатью
- StatusBadge — цветной badge по Enum статусу

## Интеграция с Ozon/WB

### Ozon FBS
```
GET unfulfilled:   POST /v3/posting/fbs/unfulfilled/list
Headers: Client-Id, Api-Key
Mark shipped:      POST /v4/posting/fbs/ship
Set tracking:      POST /v2/posting/fbs/set-track-number
Update stock:      POST /v1/product/import/stocks
```

### Wildberries FBS
```
Get orders:        GET /api/v3/orders
Headers: Authorization
Create shipment:   POST /api/v3/shipments
Update stock:      POST /api/v2/stocks
```

### New env vars needed
```
OZON_CLIENT_ID=           # уже есть в BormoStats
OZON_API_KEY=             # уже есть
WB_STATISTICS_TOKEN=      # уже есть
WB_SUPPLIER_TOKEN=        # НОВЫЙ — для создания отгрузок
```

## 10 фаз внедрения (от DDL → production)

| Phase | Что делаем | Файлы | Время |
|-------|-----------|-------|-------|
| 1 | ClickHouse миграция | `warehouse/migrations/0021_wms.sql` | 30m |
| 2 | Модели + Сервис (склады, ячейки, поставщики) | `models/wms.py`, `services/wms_service.py` | 1h |
| 3 | API endpoints | `api/v1/wms.py` (warehouses/locations/suppliers) | 1h |
| 4 | Frontend: Wms.jsx (первые 2 таба) | `pages/Wms.jsx`, `components/*.jsx` | 2h |
| 5 | Приход товара (receiving) | models + service + API + frontend | 2h |
| 6 | Задания кладовщику (tasks) | models + service + API + frontend (Kanban UI) | 3h |
| 7 | Печать этикеток | models + service + API + LabelPreview | 1h |
| 8 | Отгрузки + Перемещения + Инвентаризация | models + API + frontend | 3h |
| 9 | Ozon/WB синхронизация | `sync_service.py`, `tasks/wms.py`, `beat_schedule.py` | 2h |
| 10 | Stock MRT + дашборд | ClickHouse MRT + React stock tab | 1h |

## Ключевые уроки из глубокого изучения BormoStats

### Структура кода (на реальных файлах)

```
backend/app/
├── main.py                    — точка входа, подключает 20+ роутеров
├── api/v1/
│   ├── pim.py                 — CRUD товаров/брендов/категорий
│   ├── stocks.py              — API остатков (MetricsService + stocks.sql)
│   ├── integrations.py        — вебхуки, синхронизация
│   ├── costs.py, insights.py, kpis.py, ...
│   └── (наш новый) wms.py
├── models/
│   ├── pim.py                 — Brand/BrandCreate/BrandUpdate, Category, ProductPim
│   ├── integrations.py        — WebhookSubscription, WebhookLog
│   ├── stocks.py              — StockCurrent, StockHistory
│   └── (наш новый) wms.py
├── services/
│   ├── pim_service.py         — прямые ClickHouse запросы merge-and-insert
│   └── (наш новый) wms_service.py
├── core/
│   ├── deps.py                — DI: ChClientDependency, CurrentUserDependency
│   └── config.py              — переменные окружения
└── db/
    └── ch.py                  — ClickHouse клиент (с пулом соединений)
```

### Паттерны, которым следуем

1. **Pydantic модели:** Три класса на сущность — `EntityCreate`, `EntityUpdate`, `Entity` (Response)
2. **Сервис:** Прямые ClickHouse запросы через `ch.execute(query, params)`, паттерн merge-and-insert
3. **API:** FastAPI router с `Depends(require_admin_key_or_org_role(role))`
4. **ClickHouse:** `ReplacingMergeTree` для dimension (dim_*), `MergeTree` для staging (stg_*)
5. **Мультиаккаунтность:** Все таблицы содержат `organization_id` как первый ключ сортировки
6. **Обработка миграций:** Python-скрипт `apply_migrations.py` читает SQL из `warehouse/migrations/`

### Изученные файлы BormoStats (для референса)

```
warehouse/migrations/0019_pim.sql          → шаблон для 0021_wms.sql
backend/app/models/pim.py                  → шаблон для models/wms.py
backend/app/models/integrations.py         → шаблон для models/wms_sync.py
backend/app/api/v1/pim.py                  → шаблон для api/v1/wms.py
backend/app/services/pim_service.py        → шаблон для services/wms_service.py
backend/app/api/v1/stocks.py               → шаблон для stock endpoints
backend/app/api/v1/integrations.py         → шаблон для sync endpoints
workers/app/beat_schedule.py               → расписание (добавить WMS sync)
frontend/src/pages/Pim.jsx                 → шаблон для Wms.jsx
frontend/src/components/Layout.jsx         → добавить nav.wms
frontend/src/utils/i18n.jsx                → добавить wms.* ключи
```

## Схема работы (end-to-end)

```
1. Клиент делает заказ на Ozon/WB
2. Celery sync_ozon_fbs() / sync_wb_fbs() забирает заказ
3. Создаётся wms_task type=picking для кладовщика
4. Кладовщик видит задание в веб-морде (или Telegram)
5. Собирает товары из ячеек → отмечает «собрано»
6. Создаётся wms_task type=packing → упаковывает
7. Печатается этикетка (wms_label type=order)
8. Создаётся wms_task type=shipping → передача в отгрузку
9. wms_shipment создаётся, статус → ready
10. Celery push_shipment() отправляет статус в Ozon/WB
11. Трек-номер возвращается от МП → сохраняется
```
