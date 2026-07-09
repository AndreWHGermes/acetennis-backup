# Ozon API → BormoStats: маппинг endpoint'ов, полей и таблиц

> Создано: 08.07.2026. Актуально для версии BormoStats 1.x.

## Легенда

| Статус | Значение |
|:------:|----------|
| ✅ | Полностью покрыто. Все поля маппятся в существующие колонки |
| ⚠️ | Частично покрыто. Некоторые поля API не имеют колонок (хранятся в payload) |
| ❌ | Не покрыто. Нужна новая таблица или миграция |

---

## 1. Остатки по складам

**Endpoint:** `POST /v2/analytics/stock_on_warehouses` ✅
**Назначение:** Текущие остатки по всем складам Ozon (FBO)

| Поле API | Тип в API | Куда маппится | Статус |
|----------|:---------:|--------------|:------:|
| `sku` | int → `UInt64` | `raw_ozon_stocks_v2.sku` | ✅ |
| `warehouse_name` | string → `String` | `raw_ozon_stocks_v2.warehouse_name` | ✅ (новая колонка) |
| `item_code` | string → `String` | `raw_ozon_stocks_v2.offer_id` | ✅ |
| `item_name` | string → `String` | `raw_ozon_stocks_v2.product_name` | ✅ (новая колонка) |
| `free_to_sell_amount` | int → `Int32` | `raw_ozon_stocks_v2.free_to_sell` | ✅ (новая колонка) |
| `present_amount` | int → `Int32` | `raw_ozon_stocks_v2.present` | ✅ |
| `reserved_amount` | int → `Int32` | `raw_ozon_stocks_v2.reserved` | ✅ |
| `promised_amount` | int → `Int32` | `raw_ozon_stocks_v2.promised` | ✅ (новая колонка) |
| Весь объект | JSON | `raw_ozon_stocks_v2.payload` | ✅ |

**Старая таблица `raw_ozon_stocks`** (использует endpoint `/v1/product/info/stocks` — ❌ УСТАРЕЛ):

| Поле старой таблицы | Проблема |
|--------------------|----------|
| `ozon_product_id` | Не маппится напрямую — старый API возвращает product_id, а новый — sku |
| `warehouse_id` (UInt64) | Новый API возвращает `warehouse_name` (string), не ID |
| `present`, `reserved` | Есть, но нет `free_to_sell` и `promised` |

**⚠️ Ключевое отличие:** Старый API (`/v1/product/info/stocks`) возвращает агрегированные данные без разбивки по складам по имени. Новый API (`/v2/analytics/stock_on_warehouses`) возвращает построчно по складам с именем.

**Для перехода:** Нужно создать `raw_ozon_stocks_v2` (или использовать существующую) и переключить скрипт сбора.

### Актуальная DDL для raw_ozon_stocks_v2

```sql
CREATE TABLE IF NOT EXISTS mp_analytics.raw_ozon_stocks_v2
(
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
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(snapshot_ts)
ORDER BY (account_id, sku, snapshot_ts);
```

**Для stg_stocks** (унифицированная витрина):
```sql
-- warehouse_name нужно маппить в warehouse_id через справочник складов
-- free_to_sell → amount
-- promised_amount теряется в stg_stocks (нужно расширение таблицы)
```

**Итог:** Таблица `raw_ozon_stocks` устарела. Для новых сборок использовать `raw_ozon_stocks_v2`. После проверки — удалить `raw_ozon_stocks` или оставить для истории.

---

## 2. FBO постинги (продажи через склад Ozon)

**Endpoint:** `POST /v2/posting/fbo/list` ✅
**Назначение:** Заказы, которые Ozon собрал со своего склада и доставил покупателю

### raw_ozon_postings

| Поле API | Куда маппится | Примечание |
|----------|--------------|------------|
| `posting_number` | `raw_ozon_postings.posting_number` | ✅ Уникальный ID постинга |
| `status` | `raw_ozon_postings.status` | ✅ `awaiting_packaging`, `delivering`, `delivered`, `cancelled` |
| `created_at` | `raw_ozon_postings.created_at` | ✅ ISO datetime |
| `in_process_at` | `raw_ozon_postings.in_process_at` | ✅ Nullable |
| `shipment_date` | → `raw_ozon_postings.shipped_at` | ✅ **В FBO поле называется `shipment_date`** (не путать с FBS — там `shipment_date` тоже есть) |
| `delivering_date` | → `raw_ozon_postings.delivered_at` | ✅ |
| `cancelled_at` / `canceled_at` | `raw_ozon_postings.canceled_at` | ✅ Парсер пробует оба варианта |
| `warehouse_id` | `raw_ozon_postings.ozon_warehouse_id` | ✅ |
| Весь объект | `raw_ozon_postings.payload` | ✅ |

**⚠️ Различие FBO vs FBS в ответе:**
- FBO (`/v2/posting/fbo/list`): `{"result": {"postings": [...], "has_next": bool}}` — **dict** с ключом `postings`
- FBS (`/v3/posting/fbs/list`): `{"result": {"postings": [...], "has_next": bool}}` — то же самое
- **Не** `{"result": [...]}` (плоский массив) — это распространённая ошибка парсинга!

### raw_ozon_posting_items

| Поле API | Куда маппится | Примечание |
|----------|--------------|------------|
| `products[].sku` | `ozon_product_id` | ✅ (⚠️ В products[] поле называется `sku`, НЕ `product_id`) |
| `products[].offer_id` | `offer_id` | ✅ |
| `products[].name` | `name` | ✅ |
| `products[].quantity` | `quantity` | ✅ |
| `products[].price` | `price` | ⚠️ Верхнеуровневая цена (может быть без скидки) |
| `financial_data.products[].payout` | `payout` | ✅ Реальная выплата продавцу (только для delivered) |

**⚠️ Ключевое правило парсинга payout:**
- Для **завершённых** постингов (`status=delivered`): `payout` из `financial_data.products[]`
- Для **незавершённых**: `payout = 0` (выплата ещё не произведена)
- Не брать `product.get("payout")` — такого поля нет в products[], оно есть только в `financial_data.products[]`

---

## 3. FBS постинги (заказы со своего склада)

**Endpoint:** `POST /v3/posting/fbs/list` ✅
**Назначение:** Заказы, которые продавец собирает и отгружает со своего склада

**Для этого пользователя:** FBS НЕ активно (0 постингов). Та же структура полей, что у FBO.
**Таблицы:** `raw_ozon_postings` + `raw_ozon_posting_items` (те же, что для FBO).

---

## 4. Финансовые операции

**Endpoint:** `POST /v3/finance/transaction/list` ✅
**Назначение:** Все финансовые движения: начисления, комиссии, логистика, возвраты

### raw_ozon_finance_ops

| Поле API | Куда маппится | Примечание |
|----------|--------------|------------|
| `operation_id` (int!) | `operation_id` (String) | ⚠️ В API это число, в таблице String. Всегда str() при вставке |
| `operation_date` | `operation_ts` | ⚠️ ISO строка, парсить через dateutil.parser |
| `operation_type` | `type` | ✅ `orders`, `services`, `returns`, `compensation`, `other` |
| `amount` (float) | `amount` | ✅ Положительные = начисления, отрицательные = расходы |
| `currency_code` | `currency` | ✅ |
| Весь объект | `payload` | ✅ |

**Особенности `amount`:**
- `amount` для `orders` — выручка (положительная)
- `amount` для `services` — комиссия Ozon + логистика (отрицательная)
- Для получения чистой прибыли: суммировать все amount по account_id за период

**⚠️ Типовая ошибка:** `operation_id` — целое число, а не строка. ClickHouse ожидает String. Всегда оборачивать в `str(op.get("operation_id", ""))`.

---

## 5. Аналитика продаж по дням/SKU

**Endpoint:** `POST /v1/analytics/data` ✅
**Назначение:** Агрегированные продажи по дням и товарам (альтернатива парсингу постингов)

### Нужна новая таблица (пока вставка сырых данных)

```sql
CREATE TABLE IF NOT EXISTS mp_analytics.raw_ozon_analytics_daily
(
  ingested_at DateTime DEFAULT now(),
  account_id LowCardinality(String),
  day Date,
  sku UInt64,
  product_name String,
  ordered_units Int32 DEFAULT 0,
  revenue Float64 DEFAULT 0,
  returns Int32 DEFAULT 0,
  canceled_units Int32 DEFAULT 0,
  adv_revenue Float64 DEFAULT 0,
  adv_spent Float64 DEFAULT 0,
  payload String
)
ENGINE = ReplacingMergeTree(ingested_at)
PARTITION BY toYYYYMM(day)
ORDER BY (account_id, day, sku);
```

**Формат ответа API:**
```json
{
  "result": {
    "data": [
      {
        "dimensions": [
          {"id": "2026-07-01", "name": ""},    // day
          {"id": "1884501479", "name": "Товар"} // sku + name
        ],
        "metrics": [74, 72492, 2, 1, 5432, 980]  // ordered_units, revenue, returns, canceled_units, adv_revenue, adv_spent
      }
    ]
  }
}
```

**Маппинг:**
| Позиция в metrics | Метрика | Назначение |
|:-----------------:|---------|------------|
| 0 | `ordered_units` | Количество заказанных единиц |
| 1 | `revenue` | Выручка в рублях |
| 2 | `returns` | Количество возвратов |
| 3 | `canceled_units` | Количество отмен |
| 4 | `adv_revenue` | Выручка с рекламы (если запрошено) |
| 5 | `adv_spent` | Расходы на рекламу (если запрошено) |

**Ограничения:**
- Макс период — 1 год
- Агрегированные данные (не детальные транзакции)
- Не заменяет finance_ops для финансового учёта

---

## 6. Список товаров

**Endpoint:** `POST /v3/product/list` ✅
**Назначение:** Каталог товаров с offer_id → product_id маппингом

### Нужна новая таблица

```sql
CREATE TABLE IF NOT EXISTS mp_analytics.raw_ozon_products
(
  ingested_at DateTime DEFAULT now(),
  account_id LowCardinality(String),
  product_id UInt64,
  offer_id String,
  sku UInt64,
  name String,
  archived UInt8 DEFAULT 0,
  is_discounted UInt8 DEFAULT 0,
  has_fbo_stocks UInt8 DEFAULT 0,
  has_fbs_stocks UInt8 DEFAULT 0,
  payload String
)
ENGINE = ReplacingMergeTree(ingested_at)
ORDER BY (account_id, product_id);
```

**Маппинг полей:**
| Поле API | Поле таблицы | Примечание |
|----------|-------------|------------|
| `product_id` | `product_id` | ID товара Ozon |
| `offer_id` | `offer_id` | Артикул продавца (YR4RL8P03...) |
| `sku` | `sku` | SKU Ozon |
| `name` | `name` | Название товара |
| `archived` | `archived` | 1 если в архиве |
| `is_discounted` | `is_discounted` | 1 если есть скидка |
| `has_fbo_stocks` | `has_fbo_stocks` | Есть остатки на складе Ozon |
| `has_fbs_stocks` | `has_fbs_stocks` | Есть остатки на своём складе |

**Пагинация:** `last_id` в ответе → передать в `body["last_id"]` следующего запроса.

---

## 7. Реклама (Performance API)

**Endpoint:** `POST /v1/advertising/statistics` (синхронный, через Seller API ключи)
**ИЛИ** Performance API (через отдельный Bearer token)

### raw_ozon_ads_daily (существует)

| Поле API | Поле таблицы | Примечание |
|----------|-------------|------------|
| `date` / `day` | `day` | Дата |
| `campaign_id` / `id` | `campaign_id` | ID кампании |
| `impressions` | `impressions` | Показы |
| `clicks` | `clicks` | Клики |
| `cost` / `money_spent` | `cost` | Расходы |
| `orders` / `attributed_orders` | `orders` | Заказы с рекламы |
| `revenue` / `attributed_revenue` | `revenue` | Выручка с рекламы |

**⚠️ Ограничения:**
- `POST /v1/advertising/statistics` может не работать для всех типов кампаний
- Для полного покрытия нужен **Performance API** (отдельные Client ID/Secret + Bearer token 30 мин)
- Скрипт сбора требует `perf_api_key` в переменных окружения

---

## Сводка: что нужно создать/обновить

| Таблица | Статус | Действие |
|---------|:------:|----------|
| `raw_ozon_postings` | ✅ Существует | Без изменений |
| `raw_ozon_posting_items` | ✅ Существует | Без изменений |
| `raw_ozon_stocks` | ❌ Устарела | Заменить на v2 |
| `raw_ozon_stocks_v2` | ⚠️ Создана вручную | Добавить в миграцию 0001_init.sql |
| `raw_ozon_finance_ops` | ✅ Существует | Без изменений |
| `raw_ozon_ads_daily` | ✅ Существует | Без изменений |
| `raw_ozon_analytics_daily` | ❌ Не создана | Создать (новая миграция) |
| `raw_ozon_products` | ❌ Не создана | Создать (новая миграция) |
