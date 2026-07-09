# Анализ остатков WB по складам

## Методика проверки «что где лежит»

### 1. Какой API использовать

**Использовать СТАРЫЙ API:** `GET /api/v1/supplier/stocks?dateFrom=YYYY-MM-DD`
- Возвращает остатки по ВСЕМ складам с названиями
- Поля: warehouseName, supplierArticle, nmId, quantity, inWayToClient, inWayFromClient, quantityFull
- Rate limit: 1 запрос/мин (строгий!)

**НЕ использовать новый API** `POST /api/analytics/v1/stocks-report/wb-warehouses`
- Возвращает только по запрошенным nmId
- Фактически — только 1 склад (СПБ Шушары) вместо 12+
- Потери данных: ~95% (1081 шт vs 72 шт в тесте)

### 2. Структура ответа (проверено 08.07.2026)

```json
{
  "lastChangeDate": "2026-07-08T09:30:00",
  "warehouseName": "Электросталь",
  "supplierArticle": "YR4RL8P03",
  "nmId": 288504056,
  "quantity": 570,
  "inWayToClient": 0,
  "inWayFromClient": 0,
  "quantityFull": 570
}
```

### 3. Как хранить в BormoStats

Создана таблица `raw_wb_stocks_old_api` в ClickHouse:
```sql
CREATE TABLE raw_wb_stocks_old_api (
  ingested_at DateTime DEFAULT now(),
  run_id UUID,
  account_id LowCardinality(String),
  snapshot_ts DateTime,
  warehouse_name String,
  supplier_article String,
  nm_id UInt64,
  barcode Nullable(String),
  quantity Int32,
  in_way_to_client Int32,
  in_way_from_client Int32,
  quantity_full Int32,
  category Nullable(String),
  subject Nullable(String),
  payload String
) ...
```

### 4. Типовой запрос сводки

```sql
-- Последний снимок по каждому аккаунту
SELECT warehouse_name, account_id, supplier_article, quantity, in_way_to_client
FROM raw_wb_stocks_old_api
WHERE (account_id, snapshot_ts) IN (
    SELECT account_id, max(snapshot_ts) 
    FROM raw_wb_stocks_old_api 
    GROUP BY account_id
) AND quantity > 0
ORDER BY account_id, warehouse_name, supplier_article;

-- Итого по артикулам
SELECT account_id, supplier_article, 
       sum(quantity) as total, count() as warehouses
FROM raw_wb_stocks_old_api
WHERE (account_id, snapshot_ts) IN (...)
GROUP BY account_id, supplier_article;
```

### 5. Пример данных (Аймо, 08.07.2026)

| Склад | Город/регион | Пёрышко 3×100 | Пёрышко 8×100 | Всего |
|-------|:-----------:|:-------------:|:-------------:|:-----:|
| Электросталь | Московская обл. | 570 | — | 570 |
| Казань | Татарстан | 119 | — | 119 |
| Котовск | Тамбовская обл. | 117 | — | 117 |
| Невинномысск | Ставрополье | 71 | — | 71 |
| СПБ Шушары | Санкт-Петербург | 40 | 24 | 64 |
| Краснодар | Краснодарский кр. | 26 | 8 | 34 |
| Екатеринбург | Свердловская обл. | 33 | — | 33 |
| Сарапул | Удмуртия | 29 | — | 29 |
| Коледино | Московская обл. | 26 | — | 26 |
| Тула | Тульская обл. | 9 | — | 9 |
| Рязань (Тюшевское) | Рязанская обл. | — | 7 | 7 |
| Самара (Новосемейкино) | Самарская обл. | — | 1 | 1 |
| **ИТОГО 12 складов** | | **1 040** | **40** | **1 080** |

### 6. Как интерпретировать

- **Электросталь (52.7%)** — основной склад, оттуда идёт перераспределение
- **В пути к клиенту** (inWayToClient) — заказы в доставке, скоро спишутся
- **В пути от клиента** (inWayFromClient) — возвраты, скоро вернутся на склад
- **quantity != quantityFull** — если различаются, значит есть товары в сортировке/браке

### 7. Рабочий процесс (workflow)

1. Собрать stocks через old API → сохранить в `raw_wb_stocks_old_api`
2. Собрать supplies через `GET /api/v3/supplies` → сохранить в `raw_wb_supplies`
3. Построить сводку: какие склады, сколько товара
4. Выявить дефицит: где quantity приближается к 0
5. Сформировать поставку через `POST /api/v3/supplies`
6. Дать задание складу: сколько и чего собирать
