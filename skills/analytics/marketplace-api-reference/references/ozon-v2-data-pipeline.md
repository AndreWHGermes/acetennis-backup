# Ozon Data Pipeline v2 — новые таблицы, скрипты и cron задачи

Добавлено 08.07.2026 в рамках перехода на правильные endpoint'ы Ozon API.

## Новые таблицы

| Таблица | Назначение | Источник API |
|---------|-----------|-------------|
| `raw_ozon_stocks_v2` | Остатки по складам (warehouse_name, free_to_sell, promised) | `POST /v2/analytics/stock_on_warehouses` |
| `raw_ozon_analytics_daily` | Продажи по дням/SKU | `POST /v1/analytics/data` |
| `raw_ozon_products` | Каталог товаров со штрихкодами | `POST /v3/product/list` + `/v3/product/info/stocks-info` |
| `raw_ozon_barcodes` | Все штрихкоды товаров (у товара >1 штрихкода) | Из products |
| `stg_warehouse_tasks` | Задания на своём складе (сборка, упаковка) | Создаётся аналитиком |
| `stg_supply_plan` | План отгрузок на склады МП по неделям | Создаётся аналитиком |

## Скрипты

| Файл | Назначение |
|------|-----------|
| `/opt/data/scripts/ozon_collector_v2.py` | Универсальный сборщик Ozon (stocks_v2, analytics, products, barcodes, postings, finance). Сам создаёт таблицы через CREATE TABLE IF NOT EXISTS. |
| `/opt/data/scripts/ozon_collector.py` | Перенаправление на v2 (обратная совместимость) |
| `/opt/data/scripts/ozon_stock_summary.py` | Еженедельная сводка по остаткам Ozon (вызывается LLM cron) |

## Cron задачи

| Имя | Job ID | Расписание | Тип | Описание |
|-----|--------|:----------:|:---:|----------|
| `ozon-collector-v2` | e2b8b6c179d1 | `15,45 * * * *` (каждые 30 мин) | no_agent script | Сбор stocks_v2, analytics, products, barcodes, postings, finance |
| `ozon-stock-monday-summary` | 8b0588fd690b | `0 4 * * 1` (ПН 4:00 UTC = 7:00 МСК) | LLM cron | Еженедельная сводка по остаткам Ozon |

## Ключевые изменения парсинга

### Ozon Stocks (главное изменение)
**Было (неправильно):** `POST /v3/product/info/stocks` — возвращает stocks только с warehouse_id (число), без имён складов, без `promised_amount`
**Стало (правильно):** `POST /v2/analytics/stock_on_warehouses` — возвращает:
- `warehouse_name` — имя склада (ХОРУГВИНО_РФЦ, КОЛЕДИНО_РФЦ...)
- `free_to_sell_amount` — доступно к продаже (главный показатель)
- `present_amount` — физически на складе
- `reserved_amount` — зарезервировано под заказы
- `promised_amount` — **обещано поставщиком (в пути на склад!)**

### Ozon Products & Barcodes (новое)
- `POST /v3/product/list` — список всех товаров (как было)
- `POST /v3/product/info/stocks-info` — **НОВЫЙ endpoint** для получения штрихкодов всех товаров (ранее не использовался)

## Миграция

Файл: `/opt/data/bormostats/warehouse/migrations/0022_ozon_v2_and_warehouse.sql`
Содержит DDL для всех новых таблиц. **Не применён в ClickHouse** (нет прямого доступа к БД с хоста). Скрипт `ozon_collector_v2.py` сам создаёт таблицы при каждом запуске через `CREATE TABLE IF NOT EXISTS`.

## Структура ответа Ozon Stocks v2

```json
{
  "result": {
    "rows": [
      {
        "sku": 1782628040,
        "warehouse_name": "ХОРУГВИНО_РФЦ",
        "item_code": "YR4RL8P08",
        "item_name": "Салфетки бумажные...",
        "free_to_sell_amount": 0,
        "present_amount": 0,
        "reserved_amount": 0,
        "promised_amount": 52
      }
    ]
  }
}
```

## Структура ответа Ozon Analytics

```json
{
  "result": {
    "data": [
      {
        "dimensions": [
          {"id": "2026-07-01", "name": ""},
          {"id": "1884501479", "name": "Название товара"}
        ],
        "metrics": [74, 72492]
      }
    ]
  }
}
```
metrics = [ordered_units, revenue, returns, canceled_units]

## Связанные файлы миграции

- `0022_ozon_v2_and_warehouse.sql` — DDL новых таблиц
- `0001_init.sql` — существующие Ozon таблицы (raw_ozon_postings, raw_ozon_stocks, raw_ozon_finance_ops, raw_ozon_ads_daily)
