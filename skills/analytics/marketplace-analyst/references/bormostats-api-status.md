# BormoStats API Status & Known Issues

Обновлено: 2026-07-05

## WB API (Wildberries)

| Endpoint | Путь | Статус | Примечание |
|----------|------|:------:|------------|
| Продажи | `GET /api/v1/supplier/sales` | ✅ Работает | Требует `dateFrom`. Иногда 429 rate limit — автоматический retry через 58с |
| Заказы | `GET /api/v1/supplier/orders` | ✅ Работает | Аналогично продажам |
| Остатки | `GET /api/v1/supplier/stocks` | ⚠️ Исправлено 05.07 | **Требует `dateFrom` параметр!** Без него возвращает 400. Исправлено в `client.py` |
| Воронка | `POST /api/v2/nm-report/detail` | ❌ Сломан | Endpoint удалён WB. seller-analytics-api полностью изменился. Нужно искать новый API |
| Реклама | — | ❌ Нет модуля | Сбор рекламы WB не реализован в BormoStats |

### WB Stocks — fix
Проблема: код вызывал `GET /api/v1/supplier/stocks` без `dateFrom` → 400 Bad Request
Fix: добавлен параметр `params={"dateFrom": date.today().isoformat()}`
Файл: `collectors/wb/client.py`, метод `stocks()`

## Ozon API

| Endpoint | Путь | Статус | Примечание |
|----------|------|:------:|------------|
| Постинги FBO | `POST /v2/posting/fbo/list` | ✅ Работает | |
| Постинги FBS | `POST /v3/posting/fbs/list` | ✅ Работает | |
| Финансы | `POST /v3/finance/transaction/list` | ✅ Работает | |
| Остатки | `POST /v1/product/info/stocks` | ⚠️ Исправлено 05.07 | **Устаревший endpoint** (404). Заменён на `/v2/analytics/stock_on_warehouses` |
| Остатки (новый) | `POST /v2/analytics/stock_on_warehouses` | ✅ Работает | Возвращает `{"result": {"rows": [...]}}`. Параметры: `{"limit": N, "offset": N}` |
| Реклама | `POST /v1/advertising/statistics` | ❌ Не настроен | 404 — не включён Performance API в кабинете Ozon Seller |

### Ozon Stocks — fix
Проблема: endpoint `/v1/product/info/stocks` → 404. Старый формат: `result.items[]` c `product_id`, `offer_id`, `stocks[].present/reserved`

Fix (2 файла):
1. `collectors/ozon/endpoints.py`: `STOCKS_PATH` заменён на `/v2/analytics/stock_on_warehouses`
2. `collectors/ozon/client.py`: парсер обновлён под новый формат `result.rows[]`
3. `collectors/ozon/parsers.py`: `parse_stocks()` обновлён — обрабатывает новый формат (sku, item_code, free_to_sell_amount, reserved_amount) + legacy (product_id, offer_id, stocks[].present)

Новый формат ответа:
```json
{"result": {"rows": [
  {"sku": 1782628040, "warehouse_name": "ХОРУГВИНО_РФЦ", "item_code": "YR4RL8P08",
   "item_name": "...", "promised_amount": 0, "free_to_sell_amount": 4, "reserved_amount": 0}
]}}
```

## ClickHouse

| Таблица | Статус | Rows (05.07) | Примечание |
|---------|:------:|:------------:|------------|
| `raw_ozon_postings` | ✅ | 10 477 | Backfill 90 дней |
| `raw_ozon_finance_ops` | ✅ | 6 773 | Backfill 90 дней |
| `raw_wb_sales` | ✅ | 125 | |
| `raw_wb_orders` | ✅ | 138 | |
| `raw_ozon_stocks` | ✅ | 9 | Исправлено 05.07 |
| `raw_wb_stocks` | ⚠️ | 2 | Исправлено 05.07 (мало строк — stocks это snapshot) |
| `raw_wb_funnel_daily` | ❌ | 0 | API сломан |
| `raw_ozon_ads_daily` | ❌ | 0 | API не настроен |
| `dim_product` | ✅ | 12 | |
| `dim_category` | ❌ | 0 | Не заполнена |
| `dim_product_cost` | ❌ | 0 | Себестоимость не загружена |
| `mrt_sales_daily` | ✅ | 167 | Backfill 90 дней |
| `mrt_profit_daily` | ✅ | 167 | |
| `mrt_stock_daily` | ✅ | 11 | Исправлено 05.07 |
| `mrt_funnel_daily` | ❌ | 0 | API сломан |
| `mrt_abc_xyz_analysis` | ✅ | 6 | Рассчитан вручную 05.07 |
