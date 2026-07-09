# WB API → BormoStats ClickHouse — маппинг и пробелы

## Проверено 2026-07-08. Оба токена (Аймо, ИП) — 416 символов JWT, работают.

## Маппинг: какой API endpoint → какая таблица

| WB API Endpoint | ClickHouse таблица | Статус | Примечание |
|-----------------|-------------------|:------:|------------|
| `GET /api/v1/supplier/sales` | `raw_wb_sales` | ✅ Есть | nm_id, chrt_id, price_rub, payout_rub, quantity, srid |
| `GET /api/v1/supplier/orders` | `raw_wb_orders` | ✅ Есть | nm_id, chrt_id, price_rub, quantity, srid |
| `GET /api/v1/supplier/stocks` | `raw_wb_stocks` | ⚠️ Частично | Используется новый API (stocks-report), старая даёт БОЛЬШЕ данных |
| `POST /api/analytics/v3/sales-funnel/products/history` | `raw_wb_funnel_daily` | ✅ Есть | Но API сломан (возвращает ошибку), данных нет |
| `GET /adv/v3/fullstats` | `raw_wb_ads_daily` | ✅ Есть | Работает с 2026-07-05 |
| `GET /api/v3/supplies` | ❌ Нет таблицы | ❌ Отсутствует | Нужна `raw_wb_supplies` |
| `GET /api/v3/warehouses` | ❌ Нет таблицы | ❌ Отсутствует | Нужна `dim_warehouse` |
| `GET /api/v3/orders?status=new` | ❌ Нет таблицы | ❌ Отсутствует | Токен без прав Marketplace |
| `GET /api/v1/tariffs/commission` | ❌ Нет таблицы | ❌ Отсутствует | Только агентом по запросу |

## Пробелы в BormoStats — что нужно добавить

### 1. `raw_wb_supplies` — таблица поставок
```sql
CREATE TABLE mp_analytics.raw_wb_supplies (
    ingested_at DateTime DEFAULT now(),
    run_id UUID,
    account_id LowCardinality(String),
    supply_id String,
    name String,
    created_at DateTime,
    scan_dt Nullable(DateTime),
    closed_at Nullable(DateTime),
    reject_dt Nullable(DateTime),
    done UInt8,
    recommended_wh_id UInt64,
    cargo_type UInt8,
    payload String
) ENGINE = ReplacingMergeTree(ingested_at)
ORDER BY (account_id, supply_id);
```

Источник: `GET /api/v3/supplies?limit=100&next=0`

### 2. `dim_warehouse` — справочник складов
```sql
CREATE TABLE mp_analytics.dim_warehouse (
    warehouse_id UInt64,
    marketplace LowCardinality(String),
    name String,
    office_id Nullable(UInt64),
    cargo_type Nullable(UInt8),
    updated_at DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (marketplace, warehouse_id);
```

Источник: `GET /api/v3/warehouses` (WB), Ozon — из payload `raw_ozon_stocks`

### 3. Проблема stocks: старый API vs новый

**Старый API** (`GET /api/v1/supplier/stocks?dateFrom=`) возвращает по 38-50 записей для Аймо и ИП, включает:
- `warehouseName` — Электросталь, Казань, Котовск, Краснодар, СПБ и др.
- `supplierArticle` — артикул
- `quantity` — количество
- `nmId`, `barcode`, `inWayToClient`, `inWayFromClient`

**Новый API** (`POST /api/analytics/v1/stocks-report/wb-warehouses`) возвращает 3 записи для каждого аккаунта — только 1 склад (СПБ Шушары).

Сейчас BormoStats использует новый API. **Рекомендация:** параллельно собирать и старый API для полноты данных по складам, пока он работает.

### 4. Структура полей stocks (старый API)
```python
# Поля одной записи из GET /api/v1/supplier/stocks
{
    "lastChangeDate": "2026-07-08T09:30:00",
    "warehouseName": "Электросталь",
    "supplierArticle": "YR4RL8P03",
    "nmId": 299238616,
    "barcode": "2042180259791",
    "quantity": 570,
    "inWayToClient": 0,
    "inWayFromClient": 0,
    "quantityFull": 570,
    "category": "Салфетки",
    "subject": "Салфетки бумажные"
}
```

### 5. Структура supplies (из GET /api/v3/supplies)
```python
{
    "id": "WB-GI-214495028",
    "name": "Поставка от 04.02.2026",
    "createdAt": "2026-02-04T11:30:09Z",
    "scanDt": "2026-02-04T17:13:39Z",
    "rejectDt": None,
    "closedAt": "2026-02-04T11:36:24Z",
    "done": True,
    "recommendedWhId": 0,
    "cargoType": 1
}
```

Активная поставка: `closedAt is None AND rejectDt is None AND done = false`

### 6. Сводка по аккаунтам (08.07.2026)

| Метрика | WB Аймо | WB ИП |
|---------|:-------:|:-----:|
| Товаров на складах | YR4RL8P03: ~1204 шт, YR4RL8P08: ~72 шт | YR4RL8P03: ~81 шт, YR4RL8P08: ~14 шт |
| Складов с остатками | 14 | 3 |
| Поставок в истории | 18 (все закрыты) | 2 (все закрыты) |
| Активных поставок | 0 | 0 |
| Последняя поставка | 04.02.2026 | 07.05.2026 |
| Заказов FBS (new/confirm) | 0 | 0 |
| Рекламных кампаний | 3 | 1 |
