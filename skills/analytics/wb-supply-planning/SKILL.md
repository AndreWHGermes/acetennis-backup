---
name: wb-supply-planning
description: "Алгоритм планирования поставок на склады Wildberries И Ozon на основе остатков и динамики продаж. Охватывает 4 магазина (WB Аймо, WB ИП, Ozon Аймо, Ozon ИП) + единый центр управления складскими заданиями."
version: "2.2"
author: "Hermes"
category: "analytics"
---

# Алгоритм планирования поставок на склады WB и Ozon

## Цель
Автоматически определять, на какие склады WB и сколько товара нужно отправить, исходя из остатков и скорости продаж. Андрей Вишня работает по еженедельному циклу: понедельник — сводка, вт-ср — сборка на своём складе, чт-пт — отгрузка на WB.

## Источники данных

1. **Остатки по складам** — `raw_wb_stocks_old_api` (warehouse_name, quantity, supplier_article, in_way_to_client, in_way_from_client)
2. **Продажи** — `raw_wb_sales` (продажи с paymentSaleAmount как quantity, priceWithDisc как цена единицы)
3. **Продажи по складам** — `JSONExtractString(payload, 'warehouseName')` из raw_wb_sales
4. **Поставки** — `raw_wb_supplies` (active supplies on the way)
5. **Товары в пути** — `raw_wb_stocks_old_api.in_way_to_client`

## SQL-запрос для анализа "дней до дефицита" по каждому складу

```sql
SELECT 
  s.account_id,
  s.warehouse_name,
  s.supplier_article,
  s.quantity AS stock,
  coalesce(d.daily_sales, 0) AS daily_sales_7d,
  round(s.quantity / greatest(d.daily_sales, 0.1), 1) AS days_left,
  s.in_way_to_client AS in_transit
FROM (
  SELECT account_id, warehouse_name, supplier_article, 
         argMax(quantity, snapshot_ts) AS quantity,
         argMax(in_way_to_client, snapshot_ts) AS in_way_to_client
  FROM raw_wb_stocks_old_api
  WHERE toDate(snapshot_ts) >= today() - 1
  GROUP BY account_id, warehouse_name, supplier_article
) s
LEFT JOIN (
  SELECT 
    account_id,
    JSONExtractString(payload, 'warehouseName') AS warehouse_name,
    JSONExtractString(payload, 'supplierArticle') AS article,
    sum(JSONExtractInt(payload, 'paymentSaleAmount')) / 7.0 AS daily_sales
  FROM raw_wb_sales
  WHERE toDate(event_ts) >= today() - 8 AND toDate(event_ts) < today()
    AND is_return = 0
  GROUP BY account_id, warehouse_name, article
) d ON s.account_id = d.account_id 
   AND s.warehouse_name = d.warehouse_name 
   AND s.supplier_article = d.article
WHERE s.quantity >= 0
ORDER BY s.account_id, days_left
```

## Еженедельный цикл поставок

| День | Действие | Ответственный |
|:----:|----------|:------------:|
| **ПН 7:00** | 📊 Автоматическая сводка остатков по всем складам WB | Hermes cron |
| **ПН** | 🎯 Анализ сводки, решение: какие склады пополнять | Андрей |
| **Вт–Ср** | 📦 Сборка продукции на своём складе | Склад |
| **Чт–Пт** | 🚚 Отгрузка сформированных поставок на склады WB | Логистика |
| **ПН** | 🔄 Новая сводка → новый цикл | |

### Процесс работы

1. **Понедельник утром** прилетает отчёт: остатки по каждому складу, с метками критичности
2. **Андрей смотрит** какие склады требуют пополнения (< 14 дней запаса)
3. **Даёт команду** "сформировать поставку на {склад}" — система рассчитывает объём
4. **Система выдаёт задание складу**: артикул, количество, коробки
5. **Склад собирает** во вторник-среду
6. **В четверг/пятницу** отгружают на WB
7. **В следующий понедельник** — новая сводка, оценка результатов

## Алгоритм расчёта потребности

### Шаг 1: Рассчитать скорость продаж по товару

Для каждого товара (supplier_article / nm_id):
- Продажи за последние 7 дней / 7 = средняя скорость продаж в день
- Продажи за последние 14 дней / 14 = средняя скорость (сглаженная)

### Шаг 2: Рассчитать обеспеченность каждого склада

Для каждого склада, где есть товар:
```
Дней до исчерпания = Остаток на складе / Средняя скорость продаж
```

Если `дней до исчерпания < ПОРОГ_ПОСТАВКИ` (14 дней) → склад требует пополнения.

### Шаг 3: Определить объём поставки

```
Рекомендуемый объём = (Средняя скорость продаж × ЦЕЛЕВОЙ_ЗАПАС_ДНЕЙ) - Текущий остаток
```

Где `ЦЕЛЕВОЙ_ЗАПАС_ДНЕЙ` = 30 дней (настраивается).

Учитывать:
- Товары в пути (`in_way_to_client`, `in_way_from_client`)
- Активные поставки на этот склад (`raw_wb_supplies`)

### Шаг 4: Приоритизация складов

Склады сортируются по:
1. Критичность (дней до исчерпания < 7 → HIGH)
2. Объём продаж на складе (больше продаётся → выше приоритет)
3. Расстояние от вашего склада (опционально)

### Шаг 5: Формирование поставки

На основе рассчитанных объёмов:
1. Создать поставку через WB API: `POST /api/v3/supplies`
2. Добавить заказы в поставку: `POST /api/v3/supplies/{id}/orders`
3. Задание складу: распечатать список товаров и коробок

## ⚠️ Известные проблемы

### 4. raw_ozon_stocks_v2 — правильный endpoint для Ozon остатков
Старый парсер `ozon_collector.py` использовал `POST /v3/product/info/stocks` (возвращает по warehouse_id, без имён складов, без `promised_amount`).
**Исправлено 2026-07-08:** Новый `ozon_collector_v2.py` использует `POST /v2/analytics/stock_on_warehouses`:
- `warehouse_name` — ИМЯ склада (ХОРУГВИНО_РФЦ, КОЛЕДИНО_РФЦ), а не числовой ID
- `free_to_sell_amount` — доступно к продаже (главный показатель для планирования поставок)
- `promised_amount` — сколько обещано поставщиком (в пути на склад Ozon)
- Таблица: `raw_ozon_stocks_v2` (создана 08.07.2026)

### 5. Ozon не имеет API для создания поставок (в отличие от WB)
WB: `POST /api/v3/supplies` — можно создать поставку через API.
Ozon: **НЕТ** публичного API для создания поставок. Поставки на Ozon оформляются только через личный кабинет.
**Следствие:** Система BormoStats для Ozon может только АНАЛИЗИРОВАТЬ остатки и рекомендовать объём поставки, но не может создать поставку автоматически.

### 6. new tables: stg_warehouse_tasks and stg_supply_plan
Созданы 08.07.2026 для управления своим складом:
- `stg_warehouse_tasks` — задания на сборку/упаковку на своём складе
- `stg_supply_plan` — план отгрузок на склады МП по неделям
- `raw_ozon_analytics_daily` — продажи Ozon по дням/SKU (для расчёта avg_sales)
- `raw_ozon_products` — каталог товаров Ozon со штрихкодами
- `raw_ozon_barcodes` — все штрихкоды Ozon товаров

## Ozon Supply Planning (добавлено 08.07.2026)

### Источники данных Ozon

1. **Остатки по складам** — `raw_ozon_stocks_v2` (warehouse_name, free_to_sell, present, reserved, promised, offer_id)
2. **Продажи по дням** — `raw_ozon_analytics_daily` (ordered_units, revenue, returns по дням/SKU)
3. **Товары со штрихкодами** — `raw_ozon_products` (offer_id, barcode, images)
4. **Кабинет Ozon** — `ozon_aimo` (Аймо) и `ozon_ip` (ИП)

### SQL: Дни до дефицита Ozon

```sql
SELECT
  s.account_id,
  s.warehouse_name,
  s.offer_id,
  s.free_to_sell,
  s.promised,
  coalesce(a.daily_units, 0) AS daily_sales_7d,
  round(s.free_to_sell / greatest(a.daily_units, 0.1), 1) AS days_left
FROM (
  SELECT account_id, warehouse_name, offer_id,
         argMax(free_to_sell, snapshot_ts) AS free_to_sell,
         argMax(promised, snapshot_ts) AS promised
  FROM raw_ozon_stocks_v2
  WHERE toDate(snapshot_ts) >= today() - 1
  GROUP BY account_id, warehouse_name, offer_id
) s
LEFT JOIN (
  SELECT account_id, offer_id,
         sum(ordered_units) / 7.0 AS daily_units
  FROM raw_ozon_analytics_daily
  WHERE day >= today() - 8 AND day < today()
  GROUP BY account_id, offer_id
) a ON s.account_id = a.account_id AND s.offer_id = a.offer_id
WHERE s.free_to_sell >= 0
ORDER BY days_left
```

### SQL: Товары с нулевым остатком и продажами

```sql
-- Товары, которые закончились, но продавались
SELECT s.account_id, s.offer_id, s.product_name,
       a.ordered_units AS last_30d_units,
       a.revenue AS last_30d_revenue
FROM raw_ozon_stocks_v2 s
LEFT JOIN (
  SELECT account_id, offer_id,
         sum(ordered_units) AS ordered_units,
         sum(revenue) AS revenue
  FROM raw_ozon_analytics_daily
  WHERE day >= today() - 30
  GROUP BY account_id, offer_id
) a ON s.account_id = a.account_id AND s.offer_id = a.offer_id
WHERE (s.account_id, s.snapshot_ts) IN (
  SELECT account_id, max(snapshot_ts)
  FROM raw_ozon_stocks_v2 GROUP BY account_id
)
  AND s.free_to_sell = 0
  AND a.ordered_units > 0
GROUP BY s.account_id, s.offer_id, s.product_name, a.ordered_units, a.revenue
ORDER BY a.ordered_units DESC
```

### Еженедельный цикл (WB + Ozon вместе)

| День | Действие | 
|:----:|----------|
| **ПН 7:00** | 📊 **WB сводка** (`wb-stock-monday-summary`) — остатки по складам WB |
| **ПН 7:00** | 📊 **Ozon сводка** (`ozon-stock-monday-summary`) — остатки по складам Ozon |
| **ПН** | 🎯 Анализ обеих сводок, решение по складам для пополнения |
| **Вт–Ср** | 📦 Сборка на своём складе (задания из `stg_warehouse_tasks`) |
| **Чт–Пт** | 🚚 Отгрузка сформированных поставок на склады МП |
| **ПН** | 🔄 Новая сводка → новый цикл |

### Cron задачи Ozon

| Задача | Расписание | Скрипт | Режим |
|--------|:----------:|--------|:-----:|
| `ozon-collector-v2` | Каждые 30 мин (:15, :45) | `ozon_collector_v2.py` | no_agent |
| `ozon-stock-monday-summary` | ПН 4:00 UTC (7:00 МСК) | LLM-агент с terminal | LLM prompt |

### Штрихкоды Ozon

Собираются автоматически через `ozon_collector_v2.py`:
- `raw_ozon_products.barcode` — основной штрихкод товара
- `raw_ozon_barcodes` — все штрихкоды (у товара может быть >1)
- Для печати этикеток на складе: запросить barcode из таблицы по offer_id

### 1. Quantity в WB Sales API — paymentSaleAmount (НЕ quantity)
В API ответе `GET /api/v1/supplier/sales` поле `quantity` ОТСУТСТВУЕТ. Реальное количество — `paymentSaleAmount`.
Парсер может хранить quantity=1 (fallback) → все расчёты продаж/день будут занижены в 5-10 раз.
**Фикс:** всегда проверять `JSONExtractInt(payload, 'paymentSaleAmount')` в SQL-запросах как fallback на реальное количество.

### 2. wb_aimo и wb_ip могут давать одинаковые данные
Если оба аккаунта используют один глобальный токен — API возвращает идентичные данные.
При анализе учитывать удвоение.

### 3. Старый API stocks имеет строгий rate limit — 1 запрос/мин
После 429 ждать 60+ секунд.

## Пороговые значения (по умолчанию)

| Параметр | Значение | Пояснение |
|----------|:--------:|-----------|
| Порог поставки | 14 дней | Если запаса меньше — пора везти |
| Целевой запас | 30 дней | Сколько дней торговли должно быть на складе |
| Критический уровень | 7 дней | Срочно нужно пополнение |
| Максимум на склад | 90 дней | Не везти больше этого объёма |

## Стратегия алгоритмического буста

### Концепция
WB алгоритмы ранжирования учитывают скорость продаж (sell-through) на каждом складе. Если на конкретном складе наш товар заканчивается быстрее, чем успевают конкуренты:
1. WB повышает позицию товара в выдаче для этого региона
2. Трафик с дефицитных позиций перераспределяется на наш товар

### Расчёт приоритетных складов для поставки

Ключевой запрос для анализа:
```sql
SELECT
  s.warehouse_name, s.supplier_article,
  s.quantity AS stock,
  coalesce(d.daily_sales, 0) AS daily_sales_7d,
  s.quantity / greatest(coalesce(d.daily_sales, 0.1), 0.1) AS days_left,
  s.in_way_to_client AS in_transit
FROM (
  SELECT account_id, warehouse_name, supplier_article,
         argMax(quantity, snapshot_ts) AS quantity,
         argMax(in_way_to_client, snapshot_ts) AS in_way_to_client
  FROM raw_wb_stocks_old_api
  WHERE toDate(snapshot_ts) >= today() - 1
  GROUP BY account_id, warehouse_name, supplier_article
) s
LEFT JOIN (
  SELECT account_id,
    JSONExtractString(payload, 'warehouseName') AS warehouse_name,
    sum(JSONExtractInt(payload, 'paymentSaleAmount')) / 7.0 AS daily_sales
  FROM raw_wb_sales
  WHERE toDate(event_ts) >= today() - 8 AND toDate(event_ts) < today() AND is_return = 0
  GROUP BY account_id, warehouse_name
) d ON s.account_id = d.account_id AND s.warehouse_name = d.warehouse_name
WHERE s.quantity >= 0
ORDER BY days_left
```

### Приоритизация складов для поставки
| Приоритет | Дней осталось | Объём поставки | Действие |
|:---------:|:-------------:|:--------------:|----------|
| 🔴 **Макс** | < 2 дней | `max(30×daily_sales, 500)` | Срочная поставка в ближайшую отгрузку |
| 🟡 **Средний** | 2-14 дней | `max(14×daily_sales, 200)` | Включить в текущую отгрузку |
| 🟢 **Низкий** | > 14 дней | `max(7×daily_sales, 100)` | Доливка если осталось место |

⚠️ **Критический питфолл: quantity в raw_wb_sales**
Поле `quantity` **отсутствует** в WB API sales response. Реальное количество продаж — в `paymentSaleAmount`. Парсер старой версии всегда сохранял `quantity=1`, что занижало выручку в 9.5 раз.

**Исправление:** использовать `JSONExtractInt(payload, 'paymentSaleAmount')` в SQL-запросах или положиться на Hermes cron `wb-sales-quantity-fix` (запускается в :07/:37 каждого часа), который пересчитывает quantity из payload и перестраивает mrt_sales_daily.

Подробный анализ бага: `references/quantity-bug-analysis.md`

## Инфраструктура сбора данных

### Автоматический сбор остатков

Остатки собираются **каждый час** через Hermes cron (no_agent) скриптом:

- **Скрипт**: `~/.hermes/scripts/wb_stocks_collector.py`
- **Расписание**: `55 * * * *` (каждый час в :55)
- **Метод**: pipe скрипта в Docker-контейнер `bormostats-worker-1` через SSH
- **API**: `GET https://statistics-api.wildberries.ru/api/v1/supplier/stocks` (старый API — всё ещё работает, возвращает ВСЕ склады с названиями)
- **Таблица**: `raw_wb_stocks_old_api` в ClickHouse `mp_analytics`

Скрипт использует `httpx` и `clickhouse_connect` внутри worker-контейнера (единственное место, где эти библиотеки доступны).

### ⚠️ Питфолл: Worker-контейнер read-only

Контейнер `bormostats-worker-1` имеет **read-only rootfs**. Нельзя:
- `docker cp` — ошибка "container rootfs is marked read-only"
- Модифицировать Celery beat schedule (код встроен в образ)

**Решение**: Все изменения кода и расписания — через Hermes cron (no_agent) + standalone-скрипты, которые pipe'ятся в контейнер через `docker exec -i`.

### Еженедельный отчёт (понедельник 7:00 МСК)

- **Крон**: `wb-stock-monday-summary` (job_id: a91406cc761f)
- **Расписание**: `0 4 * * 1` (4:00 UTC = 7:00 МСК, каждый понедельник)
- **Доставка**: origin (в чат с пользователем)
- **Формат**: SQL-запросы в ClickHouse через SSH, формирование таблицы

Типовой запрос для отчёта:
```sql
SELECT account_id, warehouse_name, supplier_article, sum(quantity) as total_qty
FROM raw_wb_stocks_old_api
WHERE toDate(snapshot_ts) >= today() - 1 AND quantity > 0
GROUP BY account_id, warehouse_name, supplier_article
ORDER BY account_id, warehouse_name
```

## Учёт FBO vs FBS

- **FBO** (товар на складе WB): анализируем остатки на складах WB, планируем пополнение
- **FBS** (товар на своём складе): анализируем заказы `GET /api/v3/orders?status=new`, планируем отгрузку

Сейчас у пользователя всё через **FBO**.

## Формат еженедельного отчёта

```
📦 **Еженедельный отчёт по остаткам WB — ПН, [дата]**

**АЙМО (ООО) — всего N шт на N складах**
| Склад | Артикул | Остаток | В пути | Продажи/день | Хватит на | Статус |
|-------|---------|:-------:|:------:|:------------:|:---------:|:------:|
| ... | ... | ... | ... | ... | N дней | 🟢/🟡/🔴 |

**ИП — всего N шт на N складах**
| ... |

**⚠️ Критические склады (< 7 дней запаса):**
- [склад] — [товар] — [N] дней — СРОЧНАЯ поставка

**📋 План действий на неделю:**
- Склады для пополнения (7–14 дней): ...
- В приоритете: ...
```

## Актуальные данные (июль 2026)

Последний снимок (08.07.2026):

**АЙМО — 2 160 шт на 12 складах:**
- Электросталь: 1 140 шт Пёрышко 3×100 ✅
- Казань: 238 шт Пёрышко 3×100 ✅
- Котовск: 234 шт Пёрышко 3×100 ✅
- Невинномысск: 142 шт Пёрышко 3×100 ✅
- СПБ Шушары: 80 шт 3×100 + 48 шт 8×100
- Екатеринбург: 66 шт Пёрышко 3×100
- Сарапул: 58 шт Пёрышко 3×100
- Краснодар: 52 шт 3×100 + 16 шт 8×100
- Коледино: 52 шт Пёрышко 3×100
- Рязань: 14 шт Пёрышко 8×100 🟡 (порог)
- Самара: 2 шт Пёрышко 8×100 🔴 (1 день)
- Тула: 18 шт Пёрышко 3×100

**ИП — 331 шт на 2 складах:**
- СПБ Шушары: 180 шт Пёрышко 3×100 + 39 в пути
- Екатеринбург: 63 шт Пёрышко 3×100 + 31 в пути

