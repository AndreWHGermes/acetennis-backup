# Загрузка себестоимости товаров в BormoStats

## Источники данных

Себестоимость (закупочные цены) **не приходит через API маркетплейсов** — это внутренние данные.
Источники:
- **Google Sheets** (Lingjuan Li ведёт таблицу с колонками: Артикул, Название, Себестоимость, Закупочная цена, Логистика, Упаковка, Доставка ТК)
- **Excel-файл** (присланный в чат)

## Типичные листы в файле

| Лист | Что содержит |
|------|-------------|
| `Cебес-20260518` | **Самый свежий** — актуальные цены на май 2025 |
| `Cебес-20260312` | Предыдущая версия (март 2025) |
| `Cебес-202604` | Ещё более старая (апрель 2025) |
| `Себес` | Оригинальные цены (устаревшие, выше текущих) |

## Колонки в листе

| Колонка | Индекс | Описание |
|---------|--------|----------|
| Название товара | A | Русское название |
| **Артикул** | B | **Ключ для сопоставления** — vendor code / offer_id |
| Единица / состав | C | Формат фасовки |
| **Себестоимость, р.** | D | **Итоговая стоимость единицы** (все расходы включены) |
| Закупочная цена | E | Цена закупки в Китае (в рублях) |
| Логистика | F | Доставка из Китая до России |
| Другие расходы | G | Дополнительные расходы |
| Упаковка рукав | H | Стоимость упаковки |
| Работа упаковки | I | Стоимость работы |
| Короб интербокса | J | Внутренняя упаковка |
| Короб транспорт | K | Транспортная коробка |
| Доставка ТК | L | Доставка до склада МП |

## Сопоставление по Артикулу

### Ozon (просто)

Ozon использует **offer_id** = Артикул продавца. В `stg_sales` для Ozon:
```sql
SELECT marketplace, offer_id, count() 
FROM stg_sales 
WHERE marketplace = 'ozon' AND offer_id != ''
GROUP BY offer_id
```
✅ offer_id напрямую совпадает с Артикулом из таблицы себестоимости.

### Wildberries (сложнее)

У WB в `stg_sales` offer_id = barcode (13 цифр), а vendor code хранится как `supplierArticle` в payload стоков:

```sql
SELECT nm_id, 
       extract(payload, '"supplierArticle":"([^"]+)"') AS vendor_code
FROM raw_wb_stocks
WHERE payload LIKE '%supplierArticle%'
```

✅ nm_id → supplierArticle → Артикул из таблицы себестоимости.

## ⚠️ Проблема: Ozon payout = price (fallback в парсере)

В `collectors/ozon/parsers.py:106`:
```python
"payout": _safe_float(product.get("payout") or product.get("price"))
```

Когда Ozon API не возвращает `payout` для товара (частый случай для FBS-схем), payout подставляется как `price`.

**Последствия:**
- `price_gross` = цена товара (выручка)
- `payout` = цена товара (те же данные)
- **Формула: `profit_rub = payout - qty × cost_price_rub`**
- Комиссии Ozon, логистика, эквайринг — НЕ вычтены
- Маржа в дашборде = `(price - себестоимость) / price` — завышена

**Проверка на данных (ClickHouse):**
```sql
SELECT 
  count() AS total,
  countIf(isNotNull(payout) AND payout != price) AS diff,
  countIf(isNull(payout) OR payout = price) AS same_or_null
FROM raw_ozon_posting_items FINAL
```

**Решение:** Использовать `/v2/finance/transaction/list` (finance_ops) для получения разбивки:
- Комиссия за продажу (`commission_sales_rub`)
- Стоимость логистики (`commission_logistics_rub`)
- Стоимость доставки (`delivery_charge`)
- Стоимость возврата (`return_delivery_charge`)
- Эквайринг

Затем рассчитывать реальную выплату:
```python
payout = price - commission_sales - logistics - delivery - acquisition - return_charges
```

## ⚠️ Проблема: Ozon product_id = 0

В `dim_product_cost` таблице:
```sql
CREATE TABLE dim_product_cost (
  marketplace LowCardinality(String),
  product_id UInt64,       -- для WB: nm_id, для Ozon: ??? 
  cost_price_rub Float64,
  updated_at DateTime DEFAULT now()
)
```

У **всех Ozon товаров** `product_id = 0` и `ozon_product_id = 0` — эти поля не заполняются при сборе данных через Ozon API.

**Следствие:** INSERT с разными себестоимостями для Ozon:
```sql
INSERT INTO dim_product_cost VALUES 
  ('ozon', 0, 552.83),   -- YR4RL8P16
  ('ozon', 0, 109.28)    -- YR4RL8P03
```
ClickHouse (ReplacingMergeTree) оставит только **одну запись** для `('ozon', 0)`, так как product_id одинаковый.

**Текущее состояние:** работает только 1 Ozon-запись (YR4RL8P16, 552.83 ₽). WB работает правильно (по nm_id).

**Решение:** требуется доработка сбора Ozon-данных — заполнение `ozon_product_id` через API `/v3/product/list`. Маппинг уже получен (см. `references/ozon-product-id-mapping.md`).

## Полная модель расходов (что должно входить в себестоимость)

Пользователь (Андрей) указал, что в реальную себестоимость единицы товара входят не только закупочная цена, но и все операционные расходы:

### Переменные расходы на единицу товара
| Статья | Описание |
|--------|----------|
| 🏭 **Закупочная цена** | Цена товара у поставщика (Китай) |
| 📦 **Логистика из Китая** | Доставка до РФ (растаможка, фрахт) |
| 📦 **Логистика до склада МП** (транспортная компания) | Доставка со своего склада на склад Ozon/WB |
| 📦 **Упаковочные материалы** | Коробки, скотч, стрейч-пленка, зип-пакеты, рукав |
| 🔄 **Переупаковка товара** | Трудозатраты: распаковка, пересчёт, фасовка |
| 🏪 **Комиссия маркетплейса** | Ozon/WB за продажу (обычно % от цены) |

### Постоянные расходы (на период)
| Статья | Разнесение |
|--------|-----------|
| 🏬 **Аренда склада** | Раскидывается на все проданные единицы |
| 📦 **Периодические закупки коробок/расходников** | Раскидывается на период |
| 🛠 **Оборудование/инструмент** | Амортизация |

### Текущая ситуация в dim_product_cost

Сейчас колонка `Себестоимость, р.` в Excel-файле Lingjuan Li уже включает в себя:
- Закупочную цену
- Логистику из Китая
- Часть упаковки (рукав, короб интербокса, короб транспорт)
- Доставку ТК
- Работу упаковки

**Но НЕ включает:**
- Комиссии маркетплейса (вычитаются из payout, но payout=price — не вычитаются)
- Рекламу
- Аренду склада
- Периодические закупки расходников

### Рекомендация по улучшению модели

```python
# В dim_product_cost хранить только закупочную себестоимость (COGS)
# А остальные расходы — отдельно:
# - dim_opex_unit_cost — нормативы на единицу (упаковка, переупаковка, транспорт)
# - fact_opex_monthly — фиксированные расходы (аренда, реклама)
# - stg_finance_ops — комиссии из finance API (Ozon)
```

## Инструкция по загрузке

### Шаг 1: Получить файл

От Lingjuan Li — либо Google Sheets ссылка, либо Excel-файл.

**Google Sheets + OAuth (без google-auth модуля):**
```python
import json, urllib.request

# Прочитать refresh token
with open('/opt/data/state/google_token.json') as f:
    token_data = json.load(f)
with open('/opt/data/state/google_oauth.json') as f:
    oauth_data = json.load(f)['installed']

# Обновить access token
data = urllib.parse.urlencode({
    'client_id': oauth_data['client_id'],
    'client_secret': oauth_data['client_secret'],
    'refresh_token': token_data['refresh_token'],
    'grant_type': 'refresh_token',
}).encode()
req = urllib.request.Request(oauth_data['token_uri'], data=data,
    headers={'Content-Type': 'application/x-www-form-urlencoded'})
access_token = json.loads(urllib.request.urlopen(req).read())['access_token']

# Читать лист Google Sheets
url = f'https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/{quote(SHEET_NAME)}'
req = urllib.request.Request(url, headers={'Authorization': f'Bearer {access_token}'})
data = json.loads(urllib.request.urlopen(req).read())
values = data['values']  # [[header1, header2, ...], [row1col1, row1col2, ...], ...]
```

### Шаг 2: Пропарсить данные

Извлечь колонки: Артикул (vendor code), Себестоимость, р. (cost_price_rub). Построить dict:
```python
COSTS = {
    'YR4RL8P03': 109.28,
    'YR4RL8P08': 279.95,
    # ...
}
```

### Шаг 3: Получить маппинг из ClickHouse

```python
# Ozon — offer_id
SELECT DISTINCT offer_id FROM stg_sales 
WHERE marketplace = 'ozon' AND offer_id != ''

# WB — supplierArticle из payload стоков
SELECT nm_id, payload FROM raw_wb_stocks 
WHERE payload LIKE '%supplierArticle%'
# JSON-парсинг: json.loads(payload).get('supplierArticle')
```

### Шаг 4: Вставить в dim_product_cost

```bash
cat << SQL | ssh ... "docker exec -i bormostats-clickhouse-1 clickhouse-client --database=mp_analytics -n"
INSERT INTO dim_product_cost (marketplace, product_id, cost_price_rub) VALUES
  ('wb', 966861763, 109.28),
  ('wb', 288504056, 279.95),
  ('ozon', 0, 552.83) -- временно, пока не починен Ozon product_id
SQL
```

### Шаг 5: Перестроить marts

```sql
INSERT INTO mrt_profit_daily
SELECT ...  -- полный запрос из workers/app/sql/marts/mrt_profit_daily.sql
WHERE s.day >= '2026-07-01'
```

## Проверка результата

```sql
SELECT day, marketplace, 
       round(sum(total_cost_rub), 2) AS total_costs,
       round(sum(revenue_rub), 2) AS revenue,
       round(sum(profit_rub), 2) AS profit,
       round(avg(margin_pct), 1) AS avg_margin
FROM mrt_profit_daily
WHERE day >= '2026-07-01'
GROUP BY day, marketplace ORDER BY day DESC
```

## Модель данных

```
cost_data.xlsx → dim_product_cost ← stg_sales
                     ↓
              mrt_profit_daily
```

- `stg_sales.product_id` = String → JOIN → `dim_product_cost.product_id` = UInt64
- Для WB: product_id = nm_id (число, совпадает с WB)
- Для Ozon: product_id должен быть ozon_product_id, но сейчас = 0
