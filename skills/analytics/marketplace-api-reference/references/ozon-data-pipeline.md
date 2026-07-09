# Ozon Data Pipeline — карта сбора данных

## Endpoint'ы и их статус (проверено 08.07.2026)

| Endpoint | Назначение | Куда пишем | Собирается? |
|----------|-----------|-----------|:-----------:|
| `POST /v2/analytics/stock_on_warehouses` | Остатки по складам | `raw_ozon_stocks_v2` | ✅ каждый 30 мин |
| `POST /v2/posting/fbo/list` | FBO постинги (продажи) | `raw_ozon_postings` + `raw_ozon_posting_items` | ✅ каждый 30 мин |
| `POST /v3/posting/fbs/list` | FBS постинги (0 шт, не активно) | `raw_ozon_postings` | ✅ каждый 30 мин |
| `POST /v3/finance/transaction/list` | Финансовые операции | `raw_ozon_finance_ops` | ✅ каждый 30 мин |
| `POST /v1/analytics/data` | Аналитика продаж по дням/SKU | (новая, сырая вставка) | ✅ каждый 30 мин |
| `POST /v3/product/list` | Список товаров | (новая) | ✅ каждый 30 мин |

## Скрипты сбора

### Актуальный: /opt/data/scripts/ozon_collector_v2.py
Исправленная версия с правильными endpoint'ами:
- Stocks: `/v2/analytics/stock_on_warehouses` (вместо `/v1/product/info/stocks` — 404)
- Добавлена аналитика `/v1/analytics/data` (продажи по дням/SKU)
- Добавлен список товаров `/v3/product/list`
- Пишет в `raw_ozon_stocks_v2` (новая таблица)

### Устаревший: /opt/data/scripts/ozon_collector.py
Использует `/v1/product/info/stocks` (404) — НЕ РАБОТАЕТ для stocks.
Работает для postings, finance.

### Запуск (pipe в worker-контейнер)

Через ssh + docker exec (контейнер read-only, поэтому pipe):
```bash
cat /opt/data/scripts/ozon_collector_v2.py | \
  ssh root@172.17.0.1 "docker exec -i bormostats-worker-1 python3"
```

**Требования к окружению в контейнере:**
- `clickhouse-connect` (есть в requirements.txt)
- `httpx` (есть)
- `python-dateutil` (есть)
- ClickHouse host: `bormostats-clickhouse-1`
- Переменные окружения: `OZON_ACCOUNT_1_ID`, `OZON_ACCOUNT_1_CLIENT_ID`, `OZON_ACCOUNT_1_API_KEY`, и т.д. до OZON_ACCOUNT_9

### Запуск через Hermes cron (ozon-collector-hourly)

В Hermes создана задача `ozon-collector-hourly`:
- **Расписание:** каждые 30 мин (:15, :45)
- **Режим:** `no_agent` (скрипт запускается напрямую)
- **Скрипт:** `ozon_collector.py` (⚠️ нужно обновить на v2)
- **Доставка:** local (без уведомлений пользователю)

**Для обновления cron-задачи на v2 скрипт:**
```bash
# Заменить ozon_collector.py на ozon_collector_v2.py
# Или переименовать:
cp /opt/data/scripts/ozon_collector_v2.py /opt/data/scripts/ozon_collector.py
```

## Типовые ошибки при работе с Ozon API

### 1. POST /v2/analytics/stock_on_warehouses — правильный путь
- ⚠️ Не использовать `/v3/product/info/stocks` — возвращает 404
- ✅ Рабочий: `/v2/analytics/stock_on_warehouses`

### 2. POST /v2/posting/fbo/list — структура ответа
- Ответ: `{"result": {"postings": [...], "has_next": bool}}` — `result` это dict, не list!
- Для коллекции: `data.get("result", {}).get("postings", [])`

### 3. POST /v3/posting/fbs/list — структура ответа
- Ответ: `{"result": {"postings": [...], "has_next": bool}}` — то же что FBO (через v3)

### 4. POST /v3/finance/transaction/list — структура и даты
- Ответ: `{"result": {"operations": [...], "page_count": N, "row_count": N}}`
- `operation_date` — строка ISO datetime, нужно парсить через dateutil.parser
- `operation_id` — целое число (int), нужно str() при вставке в ClickHouse (String колонка)

### 5. POST /v1/analytics/data — метрики и измерения
- `metrics` — массив строк: `["ordered_units", "revenue", "returns", "canceled_units"]`
- `dimension` — массив: `["day", "sku"]` или `["day"]`
- Ответ: `{"result": {"data": [{"dimensions": [{"id": "дата", "name": "название"}], "metrics": [числа]}]}}`
- Значения metrics идут в том же порядке, что запрошены

### 6. clickhouse_connect insert с named args
- Правильный синтаксис: `ch.insert(table="table_name", data=batch, column_names=[...], database="db_name")`
- Неправильно: `ch.insert("db_name", "table_name", batch, column_names=[...])` — даёт "multiple values for argument 'column_names'"

### 7. container exec с pipe — таймауты
- Скрипт может выполняться >30 секунд из-за rate limits между запросами
- При запуске через Hermes cron no_agent таймаут по умолчанию 180 секунд
- Если скрипт не успевает — увеличить таймаут или уменьшить объём собираемых данных

## Таблицы Ozon в ClickHouse

### raw_ozon_stocks_v2 (создана 08.07.2026)
```sql
CREATE TABLE mp_analytics.raw_ozon_stocks_v2 (
  ingested_at DateTime DEFAULT now(),
  account_id LowCardinality(String),
  snapshot_ts DateTime,
  sku UInt64,
  warehouse_name String,
  offer_id String,
  product_name String,
  free_to_sell Int32 DEFAULT 0,
  present Int32 DEFAULT 0,
  reserved Int32 DEFAULT 0,
  promised Int32 DEFAULT 0,
  payload String
) ENGINE = MergeTree() ORDER BY (account_id, sku, snapshot_ts);
```

### raw_ozon_finance_ops (существующая)
```sql
-- operation_id: String (⚠️ int в API, нужно str() при вставке)
-- operation_ts: DateTime (⚠️ строка ISO в API, парсить через dateutil)
```

## Rate limits (эмпирически, 08.07.2026)
- Stocks: ~1-2 запроса/сек
- Postings: ~1-2 запроса/сек
- Finance: ~1-2 запроса/сек, до 500 записей за раз
- Analytics: ~2-3 запроса/сек

## Связанные референсы

- `references/ozon-api-bormostats-mapping.md` — полный маппинг полей API → таблицы BormoStats
