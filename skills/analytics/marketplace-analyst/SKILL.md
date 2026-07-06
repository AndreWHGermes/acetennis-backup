---
name: marketplace-analyst
description: "Аналитик данных маркетплейсов (BormoStats). Умеет делать SQL-запросы в ClickHouse, анализировать продажи, рентабельность, остатки, воронку, рекламу. 4 магазина: Озон Аймо, Озон ИП, WB Аймо, WB ИП."
version: "1.2"
author: "Hermes"
trigger: "вопросы по данным маркетплейсов, аналитика продаж, отчёты по магазинам"
---

# Marketplace Analyst — Аналитик данных маркетплейсов

## Доступ к данным

### SSH ключ
```bash
SSH_KEY="/opt/data/home/.ssh/id_ed25519"
SSH_HOST="172.17.0.1"  # или 91.132.57.16 (acetennis.ru) — если первый сбрасывает соединение
```

### ClickHouse на сервере (через Docker)
```bash
ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null root@$SSH_HOST \
  'docker exec bormostats-clickhouse-1 clickhouse-client -q "SQL QUERY"'
```

База данных: **mp_analytics**

Для длинных SQL используй pipe через HERE-doc (избегает проблем с экранированием кавычек):
```bash
ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no root@$SSH_HOST bash -s << 'HEREDOC'
PASSWORD=$(grep CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2)
docker exec bormostats-clickhouse-1 clickhouse-client -u analytics_app --password "$PASSWORD" -d mp_analytics -q "
SELECT account_id, count() as orders, round(sum(price_gross), 2) as revenue
FROM stg_sales WHERE day = '2026-07-05' AND is_return = 0
GROUP BY account_id ORDER BY account_id
"
HEREDOC
```

Или Python-скрипт через pipe в worker контейнер (для сложной логики):
```bash
cat script.py | ssh -i "$SSH_KEY" root@$SSH_HOST \
  'docker exec -i -w /app/workers bormostats-worker-1 python3'
```

### ⚡ Real-time sales check (быстрый ответ на "сколько сегодня продали")

Смотри **references/daily-sales-check.md** — готовая команда для SSH + ClickHouse.


### 🔑 Dual .env locations

| Файл | Где | Содержит |
|------|-----|----------|
| `/opt/data/bormostats/.env` | Hermes контейнер (локально) | WB токены, CH пароль, админ ключ |
| `/opt/bormostats/.env` | Docker хост (172.17.0.1) | **Ozon** + WB токены, все credentials |

**Важно:** Ozon credentials (`OZON_ACCOUNT_1_*`, `OZON_ACCOUNT_2_*`) живут ТОЛЬКО на Docker хосте (172.17.0.1) в `/opt/bormostats/.env`. Локальный `.env` их не содержит. При необходимости выполнить Ozon API запрос — либо SSH на хост, либо читай env с хоста через `ssh "cat /opt/bormostats/.env | grep OZON"`.

**Пароли могут обрезаться в терминале** — см. `references/password-retrieval.md` для трёх способов безопасного получения credentials.

---

## 4 магазина (account_id)

| ID | Название | Маркетплейс | Описание |
|----|----------|-------------|----------|
| `ozon_aimo` | Аймо (Ozon) | Ozon | Основной юр.лицо на Ozon |
| `ozon_ip` | ИП HomeAssist (Ozon) | Ozon | ИП на Ozon |
| `wb_aimo` | Аймо (WB) | Wildberries | Основной юр.лицо на WB |
| `wb_ip` | ИП (WB) | Wildberries | ИП на WB |

**marketplace:** `'ozon'` или `'wb'`

---

## Схема базы данных

### Сырые данные (raw_*) — от API маркетплейсов

#### raw_wb_sales — продажи Wildberries
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | wb_aimo / wb_ip |
| srid | String | ID продажи |
| event_ts | DateTime | Дата события |
| nm_id | UInt64 | ID товара WB |
| chrt_id | UInt64 | ID характеристики |
| quantity | UInt16 | Количество |
| price_rub | Float64 | Цена |
| payout_rub | Float64 | Выплата |
| is_return | UInt8 | 1 = возврат |
| payload | String | JSON с деталями |

#### raw_wb_orders — заказы Wildberries
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | wb_aimo / wb_ip |
| srid | String | ID заказа |
| event_ts | DateTime | Дата |
| nm_id | UInt64 | ID товара |
| chrt_id | UInt64 | ID характеристики |
| quantity | UInt16 | Количество |
| price_rub | Float64 | Цена |
| payload | String | JSON |

#### raw_wb_stocks — остатки Wildberries
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | wb_aimo / wb_ip |
| snapshot_ts | DateTime | Время снимка |
| nm_id | UInt64 | ID товара |
| chrt_id | UInt64 | ID характеристики |
| sku | String | Штрихкод |
| warehouse_id | UInt64 | ID склада |
| amount | Int32 | Остаток (может быть < 0) |

#### raw_wb_funnel_daily — воронка продаж WB (по дням)
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | wb_aimo / wb_ip |
| day | Date | Дата |
| nm_id | UInt64 | ID товара |
| open_card_count | UInt64 | Открытия карточки |
| add_to_cart_count | UInt64 | Добавления в корзину |
| orders_count | UInt64 | Заказы (шт) |
| orders_sum_rub | Float64 | Сумма заказов |
| buyouts_count | UInt64 | Выкупы |
| buyouts_sum_rub | Float64 | Сумма выкупов |
| cancel_count | UInt64 | Отмены |
| cancel_sum_rub | Float64 | Сумма отмен |
| add_to_cart_conv | Float64 | Конверсия в корзину |
| cart_to_order_conv | Float64 | Конверсия корзина→заказ |
| buyout_percent | Float64 | % выкупа |

#### raw_ozon_postings — отправления Ozon
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | ozon_aimo / ozon_ip |
| posting_number | String | Номер отправления |
| status | String | Статус (delivered, cancelled, etc) |
| created_at | DateTime | Дата создания |
| in_process_at | DateTime | В обработке |
| shipped_at | DateTime | Отгружено |
| delivered_at | DateTime | Доставлено |
| canceled_at | DateTime | Отменено |

#### raw_ozon_posting_items — товары в отправлениях Ozon
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | |
| posting_number | String | |
| ozon_product_id | UInt64 | ID товара Ozon (из поля `sku` в ответе API!) |
| offer_id | String | ID предложения |
| name | String | Название товара |
| quantity | UInt16 | Количество |
| price | Float64 | Цена |
| payout | Float64 | Выплата продавцу (после комиссии) |

**⚠️ Критические баги парсера (ИСПРАВЛЕНЫ 2026-07-05):**

1. **`product_id` → `sku`:** В API Ozon `posting.products[]` использует поле `sku`, не `product_id`. Парсер использовал `product.get("product_id")` → всегда 0. **Фикс:** `product.get("sku")`.

2. **`payout` из `financial_data.products`:** Парсер брал `payout` из верхнего уровня `products[]`, где этого поля нет → fallback на `price`. Реальная выплата находится в `financial_data.products[]`, где:
   ```json
   // financial_data.products для delivered-заказа:
   {
     "product_id": 1782628046,
     "price": 279,           // что заплатил покупатель (со скидками)
     "payout": 228.78,       // что получает продавец (после комиссии)
     "commission_amount": -50.22,  // комиссия Ozon
     "commission_percent": 18,
     "old_price": 599,       // исходная цена до скидок
     "total_discount_value": 320
   }
   ```
   **Фикс:** Парсер строит `payout_map[product_id → payout]` из `financial_data.products` и использует его для маппинга по `sku`. Для незавершённых заказов `payout = 0` (что корректно — выплаты ещё нет).

3. **WB payout в копейках:** WB API возвращает `ppvzForPay` в копейках. Парсер не делил на 100 → аномальные выплаты (миллиарды). **Фикс:** `payout_rub = ppvzForPay / 100.0`.

**Анализ статусов Ozon отправлений** — см. `references/ozon-status-breakdown.md` для разбивки по статусам (awaiting_packaging, delivering, delivered, cancelled).

#### raw_wb_ads_daily — реклама Wildberries (новая, с 2026-07-05)
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | LowCardinality(String) | wb_aimo / wb_ip |
| day | Date | Дата |
| campaign_id | String | ID кампании |
| campaign_name | String | Название |
| advert_type | UInt8 | Тип кампании |
| impressions | UInt64 | Показы |
| clicks | UInt64 | Клики |
| cost | Float64 | Расходы |
| orders | UInt64 | Заказы |
| revenue | Float64 | Выручка |
| atbs | UInt64 | Добавления в корзину |

**Источник:** `GET /adv/v3/fullstats` → парсер `parse_ads_daily`
**Трансформ:** `wb_ads_to_stg.sql` → `stg_ads_daily`

#### raw_ozon_stocks — остатки Ozon
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | |
| snapshot_ts | DateTime | Время снимка |
| ozon_product_id | UInt64 | ID товара |
| offer_id | String | ID предложения |
| warehouse_id | UInt64 | ID склада |
| present | Int32 | Наличие на складе |
| reserved | Int32 | Зарезервировано |

#### raw_ozon_finance_ops — финансовые операции Ozon
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | |
| operation_id | String | ID операции |
| operation_ts | DateTime | Дата операции |
| type | String | orders / returns / services / compensation / other |
| amount | Float64 | Сумма (+доход, −расход) |
| payload | String | JSON с деталями (комиссии, доставка, услуги) |

**Типы финансовых операций:**
- `orders` — заказы (доход, +)
- `returns` — возвраты (расход, −)
- `services` — услуги/комиссии (расход, −): комиссия маркетплейса, логистика, хранение
- `compensation` — компенсации (обычно +)
- `other` — прочее (эквайринг и т.д.)

#### raw_ozon_ads_daily — реклама Ozon (пока нет данных)
| Колонка | Тип | Описание |
|---------|-----|----------|
| account_id | String | |
| day | Date | |
| campaign_id | String | ID кампании |
| impressions | UInt64 | Показы |
| clicks | UInt64 | Клики |
| cost | Float64 | Расходы |
| orders | UInt64 | Заказы с рекламы |
| revenue | Float64 | Выручка с рекламы |

### Трансформированные данные (stg_*) — очищенные и унифицированные

#### stg_sales — продажи (единая для WB и Ozon)
| Колонка | Тип | Описание |
|---------|-----|----------|
| event_ts | DateTime | Дата продажи |
| marketplace | String | 'wb' / 'ozon' |
| account_id | String | ID магазина |
| order_id | String | ID заказа |
| posting_number | String | Номер отправления (Ozon) |
| product_id | String | ID товара |
| nm_id | Nullable(UInt64) | WB ID |
| ozon_product_id | Nullable(UInt64) | Ozon ID |
| qty | Int64 | Количество (+продажа, −возврат) |
| price_gross | Float64 | Цена продажи |
| payout | Nullable(Float64) | Выплата (после комиссии) |
| is_return | UInt8 | Флаг возврата |

#### stg_orders — заказы (единая для WB и Ozon)
| Колонка | Тип | Описание |
|---------|-----|----------|
| event_ts | DateTime | Дата события |
| marketplace | String | 'wb' / 'ozon' |
| account_id | String | ID магазина |
| order_id | String | ID заказа |
| posting_number | Nullable(String) | Номер отправления (Ozon) |
| product_id | String | ID товара |
| nm_id | Nullable(UInt64) | WB nm_id |
| ozon_product_id | Nullable(UInt64) | Ozon product_id |
| qty | Int64 | Количество |
| price_gross | Float64 | Цена |
| last_change_ts | DateTime | Дата последнего изменения |
| meta_json | String | JSON с деталями |

#### stg_stocks — остатки (единая)
| Колонка | Тип | Описание |
|---------|-----|----------|
| day | Date | Дата снимка |
| marketplace | String | 'wb' / 'ozon' |
| account_id | String | ID магазина |
| product_id | String | ID товара |
| nm_id | Nullable(UInt64) | WB nm_id |
| ozon_product_id | Nullable(UInt64) | Ozon product_id |
| stock_qty | Int64 | Остаток (может быть < 0 при излишках) |
| warehouse_id | Nullable(UInt64) | ID склада |

#### stg_finance_ops — финансы Ozon (stg)
После трансформации из raw_ozon_finance_ops с разбором JSON payload.
| Колонка | Тип | Описание |
|---------|-----|----------|
| day | Date | Дата операции |
| account_id | String | ozon_aimo / ozon_ip |
| operation_id | String | ID операции |
| posting_number | Nullable(String) | Номер отправления (из JSON) |
| type | String | orders / returns / services / compensation / other |
| amount | Float64 | Сумма операции |
| commission_sales_rub | Nullable(Float64) | Комиссия за продажу |
| commission_logistics_rub | Nullable(Float64) | Стоимость логистики |
| storage_rub | Nullable(Float64) | Стоимость хранения |
| payout_rub | Nullable(Float64) | Выплата продавцу |
| delivery_charge | Nullable(Float64) | Стоимость доставки |
| return_delivery_charge | Nullable(Float64) | Стоимость возврата |
| accruals_for_sale | Nullable(Float64) | Начисления за продажу |
| meta_json | String | JSON payload полностью |

### Витрины данных (mrt_*) — для дашбордов и аналитики

#### mrt_sales_daily — продажи по дням
| Колонка | Описание |
|---------|----------|
| day, marketplace, account_id, product_id | Ключ |
| qty | Количество продаж (+продажа, −возврат) |
| revenue | Выручка (price_gross) |
| payout | Выплата после комиссий |
| returns_qty | Количество возвратов |

```sql
-- Пример: продажи по магазину за период
SELECT day, sum(qty), round(sum(revenue), 0) AS rev
FROM mp_analytics.mrt_sales_daily
WHERE account_id = 'wb_aimo'
  AND day >= '2026-07-01'
GROUP BY day ORDER BY day
```

#### mrt_profit_daily — рентабельность по дням/товарам
| Колонка | Описание |
|---------|----------|
| day, marketplace, account_id | Ключ |
| product_id, product_name | Товар |
| revenue_rub | Выручка |
| payout_rub | Выплата (⚠️ для Ozon может = price, см. raw_ozon_posting_items) |
| cost_price_rub | Себестоимость единицы (из dim_product_cost) |
| total_cost_rub | Полная стоимость (qty × cost_price_rub) |
| profit_rub | Прибыль (payout - total_cost_rub) |
| margin_pct | Маржа % |
| quantity | Количество |
| return_qty | Возвраты |

**⚠️ Что НЕ учтено в profit_rub:**
`profit_rub = sum(payout) - sum(qty × cost_price_rub)`
В расходах — **только себестоимость закупа**. Не учтены:
- Комиссии маркетплейса (Ozon/WB) — сидят внутри `payout`, если функция их вычла; для Ozon часто payout=price → не вычтены
- Логистика до склада МП (транспортная компания)
- Упаковочные материалы (коробки, скотч, стрейч-пленка)
- Переупаковка товара (трудозатраты)
- Аренда склада
- Реклама (собирается отдельно, но не входит в profit)
- Эквайринг / налоги
- Периодические закупки коробок и расходников

**Полная модель расходов** — см. раздел "Полная модель расходов (OPEX)" ниже.

#### mrt_funnel_daily — воронка продаж
| Колонка | Тип | Описание |
|---------|-----|----------|
| day, marketplace, account_id, product_id | Date,String,String,String | Ключ |
| views | UInt64 | Открытия карточки товара (open_card_count из API WB) — это не поисковые просмотры, а именно заходы на карточку |
| adds_to_cart | UInt64 | Добавления в корзину |
| orders | UInt64 | Заказы |
| cr_order | Float64 | Конверсия в заказ (orders/views) |
| cr_cart | Float64 | Конверсия в корзину (adds_to_cart/views) |

**Важно:** `views` в mrt_funnel_daily соответствует `open_card_count` из API Wildberries — это **открытия карточки товара**, а не просмотры в поиске/категории.

#### mrt_stock_daily — остатки по дням
| Колонка | Описание |
|---------|----------|
| day, marketplace, account_id, product_id | Ключ |
| stock_end | Остаток на конец дня |

#### mrt_ads_daily — реклама (пока пусто, API не подключён)
#### mrt_ad_performance_daily — performance рекламы
| Колонка | Описание |
|---------|----------|
| cost_rub, revenue_rub | Расходы и доход |
| drr_pct | Доля рекламных расходов |
| roas | ROI рекламы |
| acos_pct | % рекламных расходов от продаж |
| cpc_rub, cpm_rub | Стоимость клика/показов |
| conversion_pct | Конверсия |

#### mrt_breakeven_daily — точка безубыточности по товарам
| Колонка | Тип | Описание |
|---------|-----|----------|
| day, marketplace, account_id, product_id | Date,String,String,String | Ключ |
| current_price | Float64 | Текущая цена продажи |
| cost_price | Float64 | Себестоимость товара |
| commission_pct | Float32 | Комиссия маркетплейса % |
| logistics_rub | Float64 | Стоимость логистики за ед. |
| breakeven_price | Float64 | Цена безубыточности |
| min_recommended_price | Float64 | Мин. рекомендуемая цена |

**Формула цены безубыточности:**
```
breakeven_price = cost_price / (1 - commission_pct/100) + logistics_rub
```
Если `current_price < breakeven_price` — товар продаётся в убыток.

#### mrt_abc_xyz_analysis — ABC-XYZ анализ товаров
| Колонка | Описание |
|---------|----------|
| day, marketplace, account_id, product_id | Ключ |
| revenue_60d | Выручка за 60 дней |
| share_pct | Доля в выручке |
| cumulative_share_pct | Накопленная доля |
| abc_class | A (80%), B (15%), C (5%) |
| daily_mean_qty | Среднедневные продажи |
| cv_pct | Коэффициент вариации |
| xyz_class | X (<10%), Y (10-25%), Z (>25%) |

**Значение ABC-XYZ:**
- **AX** — топ товары со стабильным спросом
- **AY** — топ товары с колеблющимся спросом
- **AZ** — топ товары с непредсказуемым спросом
- **BX** — средние товары со стабильным спросом
- **CZ** — низкодоходные непредсказуемые (кандидаты на снятие)

#### mrt_pnl_monthly — P&L по месяцам
| Колонка | Описание |
|---------|----------|
| month, organization_id, marketplace, account_id | Ключ |
| revenue_rub | Выручка (price_gross из stg_sales) |
| commission_rub | Комиссии МП + логистика (из stg_finance_ops, type='services') |
| logistics_rub | 0 (объединено с commission_rub из services) |
| returns_cost_rub | Стоимость возвратов (из stg_finance_ops, type='returns') |
| gross_profit_rub | Валовая прибыль |
| ad_cost_rub | Расходы на рекламу |
| additional_expenses_rub | Доп. расходы: аренда склада (пропорционально выручке) + налог УСН 6% |
| operating_profit_rub | Операционная прибыль |
| ebitda_rub | EBITDA (= operating_profit, без амортизации) |
| net_profit_rub | Чистая прибыль |
| margin_pct | Маржа % |

**Источники данных:**
- `revenue_rub` = sum of `price_gross` from `stg_sales` (цена, которую заплатил покупатель)
- `commission_rub` = abs(amount) from `stg_finance_ops` WHERE type='services' (комиссия + логистика Ozon)
- `returns_cost_rub` = abs(amount) from `stg_finance_ops` WHERE type='returns'
- `cogs_rub` = sum(qty × cost_price_rub) from stg_sales JOIN dim_product_cost
- `ad_cost_rub` = sum(cost) from `stg_ads_daily`
- `additional_expenses_rub` = аренда (81 380 ₽/мес, распределяется пропорционально доле в выручке) + налог УСН 6% от revenue

**Формулы:**
```
gross_profit = revenue - commission - logistics - returns - cogs
operating_profit = gross_profit - ad_cost
ebitda = operating_profit (без амортизации)
net_profit = ebitda - additional_expenses (аренда + налог)
margin = net_profit / revenue * 100
```

**SQL (модуль):** `/opt/bormostats/workers/app/sql/marts/mrt_pnl_monthly.sql`
**Backend API:** `pnl_service.py` на порту 18080 (endpoint `/api/pnl`)

#### mrt_supply_planning_daily — планирование поставок
| Колонка | Тип | Описание |
|---------|-----|----------|
| day, marketplace, account_id, product_id | Date,String,String,String | Ключ |
| product_name | String | Название товара |
| avg_sales_7d | Float64 | Средние продажи в день за 7 дней |
| avg_sales_14d | Float64 | Средние продажи в день за 14 дней |
| avg_sales_30d | Float64 | Средние продажи в день за 30 дней |
| latest_stock | Int32 | Текущий остаток |
| days_until_stockout | Float64 | Дней до дефицита = stock / avg_sales_7d |
| reorder_qty | UInt32 | Рекомендуемый заказ |
| is_critical | UInt8 | Критический остаток (1 = да) |

### Справочники (dim_*)

#### dim_product_cost — себестоимость товаров
| Колонка | Тип | Описание |
|---------|-----|----------|
| marketplace | String | 'wb' / 'ozon' |
| product_id | UInt64 | ID товара (для WB = nm_id, для Ozon = product_id из API) |
| cost_price_rub | Float64 | Себестоимость в рублях |
| updated_at | DateTime | Дата обновления |

**Маппинг товаров по артикулу:**
- Для WB: vendor_code (supplierArticle) извлекается из payload `raw_wb_stocks` (поле `supplierArticle`), маппится на nm_id
- Для Ozon: offer_id → product_id получается через API `POST /v3/product/list`, сохраняется в dim_product и dim_product_cost

**Важно:** profit в `mrt_profit_daily` рассчитывается через `sum(payout)`, а не `sum(price_gross)`. Для WB поле `payout` содержит кумулятивные выплаты по заказу (а не за единицу), из-за чего profit_rub может быть аномально большим (миллиарды). Это изолированная проблема WB — для Ozon profit считается корректно.

**Загрузка себестоимости:** См. `references/product-cost-loading.md`



#### dim_product — товары
| Колонка | Описание |
|---------|----------|
| marketplace, account_id, product_id | Ключ |
| nm_id, chrt_id, sku | WB идентификаторы |
| offer_id, ozon_product_id | Ozon идентификаторы |
| title, brand, category | Название, бренд, категория |

#### dim_account — магазины
| Колонка | Описание |
|---------|----------|
| account_id | ozon_aimo / ozon_ip / wb_aimo / wb_ip |
| marketplace | ozon / wb |
| title | Название |
| organization_id | Организация |

#### dim_category — категории товаров
| Колонка | Описание |
|---------|----------|
| category_id | ID категории |
| name | Название |
| parent_id | Родительская категория |
| path | Полный путь |

#### dim_ad_campaign — рекламные кампании
| Колонка | Тип | Описание |
|---------|-----|----------|
| campaign_id | String | ID кампании |
| marketplace | String | ozon / wb |
| account_id | String | ID магазина |
| title | String | Название кампании |
| status | String | Статус |
| daily_budget | Nullable(Float64) | Дневной бюджет |
| current_cpm | Nullable(Float64) | Текущий CPM |
| current_cpc | Nullable(Float64) | Текущий CPC |
| created_at | DateTime | Дата создания |
| updated_at | DateTime | Дата обновления |

#### dim_warehouse — склады
| Колонка | Тип | Описание |
|---------|-----|----------|
| warehouse_id | UInt64 | ID склада |
| marketplace | String | ozon / wb |
| name | Nullable(String) | Название склада |

*Примечание: таблица может отсутствовать в БД — warehouse_id есть в raw_wb_stocks, raw_ozon_stocks, stg_stocks, но может не быть в dim. Если нужно — создай Materialized View из payload.*

### Системные таблицы (sys_*)

#### sys_task_runs — журнал выполнения задач ETL
| Колонка | Описание |
|---------|----------|
| task_name | Имя задачи |
| started_at, finished_at | Время |
| status | success / failed / skipped |
| rows_ingested | Строк обработано |
| message | Сообщение |

#### sys_watermarks — водяные знаки последнего сбора
| Колонка | Описание |
|---------|----------|
| source | Источник данных |
| account_id | Магазин |
| watermark_ts | Время последнего сбора |

### Представления (v_*)

#### v_kpi_sales_30d — KPI продаж за 30 дней
| Колонка | Описание |
|---------|----------|
| marketplace, account_id | |
| revenue_30d | Выручка за 30 дней |
| qty_30d | Количество за 30 дней |
| returns_30d | Возвраты за 30 дней |

#### v_kpi_ads_30d — KPI рекламы за 30 дней
| Колонка | Тип | Описание |
|---------|-----|----------|
| marketplace | String | ozon / wb |
| account_id | String | ID магазина |
| cost_30d | Float64 | Расходы на рекламу за 30 дней |
| revenue_30d | Float64 | Выручка с рекламы за 30 дней |
| acos_30d | Float64 | ACOS за 30 дней (cost/revenue) |

*Примечание: данных нет, пока не настроен сбор рекламы.*

---

## Архитектура ETL

```
WB API ─→ raw_wb_sales ──┐
        ─→ raw_wb_orders ─┤
        ─→ raw_wb_stocks ─┤
        ─→ raw_wb_funnel ─┤
                          ├──→ stg_sales ─→ mrt_sales_daily
Ozon API ─→ raw_ozon_postings ─┤  stg_orders     mrt_profit_daily
         ─→ raw_ozon_stocks ──┤  stg_stocks     mrt_stock_daily
         ─→ raw_ozon_finance ──┤  stg_funnel     mrt_funnel_daily
         ─→ raw_ozon_ads ─────┘  stg_finance    mrt_ads_daily
                                stg_ads        mrt_breakeven
                                              mrt_supply_planning
```

**Transform (raw → stg):** Каждые 30 мин (в :05 и :35)
**Marts (stg → mrt):** Каждые 30 мин (в :20 и :50)
**Сбор данных (API → raw):** Каждые 15-30 мин

---

---

## Планирование отгрузок (Shipment Planning)

Когда пользователь просит сформировать задание на отгрузку — проанализировать остатки и подготовить план поставки товаров на склады маркетплейсов.

### Источники данных

| Что нужно | Где взять | SQL |
|-----------|-----------|-----|
| Продажи по складам WB | `raw_wb_sales.payload` → `JSONExtractString(payload, 'warehouseName')` | `SELECT wh, nm_id, sum(quantity) as qty FROM (SELECT JSONExtractString(payload,'warehouseName') as wh, nm_id, quantity FROM raw_wb_sales WHERE toDate(event_ts) >= today()-14) GROUP BY wh, nm_id ORDER BY wh, qty DESC` |
| Остатки WB по складам | `raw_wb_stocks.payload` → `JSONExtractString(payload, 'warehouseName')`, `amount` | `SELECT account_id, nm_id, amount, JSONExtractString(payload,'warehouseName') as wh FROM raw_wb_stocks` |
| Остатки Ozon | `raw_ozon_stocks.present` | `SELECT account_id, ozon_product_id, offer_id, present, reserved FROM raw_ozon_stocks` |
| Продажи по товарам | `stg_sales` (за 14-30 дней) | `SELECT product_id, nm_id, sum(qty) as total_qty, round(sum(price_gross)) as revenue FROM stg_sales WHERE day >= today()-14 GROUP BY product_id, nm_id ORDER BY total_qty DESC` |
| Артикул (vendor_code) | `JSONExtractString(payload, 'supplierArticle')` из raw_wb_sales | `SELECT nm_id, JSONExtractString(payload,'supplierArticle') as article FROM raw_wb_sales WHERE nm_id > 0` |

### Процедура планирования

#### 1. Собрать все товары с продажами за 14 дней
```sql
SELECT marketplace, account_id, product_id, nm_id, ozon_product_id,
       offer_id, sum(qty) as qty, round(sum(price_gross)) as rev
FROM mp_analytics.stg_sales
WHERE day >= today() - 14
GROUP BY marketplace, account_id, product_id, nm_id, ozon_product_id, offer_id
ORDER BY marketplace, account_id, qty DESC
```

#### 2. Проверить текущие остатки на складах WB
```sql
-- WB stocks with warehouse names from payload
SELECT account_id, nm_id, amount,
       JSONExtractString(payload, 'warehouseName') as warehouse_name,
       JSONExtractString(payload, 'supplierArticle') as article,
       JSONExtractInt(payload, 'inWayToClient') as in_way
FROM mp_analytics.raw_wb_stocks
WHERE amount > 0
ORDER BY account_id, amount DESC
```

#### 3. Анализ продаж WB по складам (для планирования FBO-отгрузок)
```sql
SELECT JSONExtractString(payload, 'warehouseName') as wh,
       nm_id, 
       JSONExtractString(payload, 'supplierArticle') as article,
       count() as sales_count,
       sum(quantity) as total_qty
FROM mp_analytics.raw_wb_sales
WHERE toDate(event_ts) >= today() - 14
GROUP BY wh, nm_id, article
ORDER BY wh, total_qty DESC
```

#### 4. Проверить Ozon stockouts (present = 0 у товаров с продажами)
```sql
SELECT s.account_id, s.ozon_product_id, i.offer_id, 
       i.name as product_name,
       s.present, s.reserved,
       sum(st.qty) as sales_14d
FROM mp_analytics.raw_ozon_stocks s
LEFT JOIN mp_analytics.stg_sales st 
  ON st.ozon_product_id = s.ozon_product_id AND st.account_id = s.account_id 
  AND st.day >= today() - 14
LEFT JOIN mp_analytics.raw_ozon_posting_items i 
  ON i.ozon_product_id = s.ozon_product_id AND i.account_id = s.account_id
WHERE s.present = 0
GROUP BY s.account_id, s.ozon_product_id, i.offer_id, i.name, s.present, s.reserved
ORDER BY sales_14d DESC
```

#### 5. Прогноз потребности

**Формула:**
```
avg_daily_sales = sum(qty_14d) / 14
days_until_stockout = current_stock / avg_daily_sales
reorder_qty = avg_daily_sales * days_to_cover (14-30 дней)
```

**Рекомендация по коробкам:**
Если нет данных о прошлых отгрузках — оценивай по продажам:
- 1 коробка ≈ 300-500 шт для мелких товаров (салфетки)
- Для точных данных запроси у пользователя: "Сколько единиц товара помещается в одну коробку/картонную упаковку?"

#### 6. Формат ответа

```
📦 ЗАДАНИЕ НА ОТГРУЗКУ

По магазину: [магазин]

1. [Товар/артикул] → [Склад/город]
   - Продажи: [X] шт/день
   - Остаток: [Y] шт
   - Хватит на: [N] дней ⚠️/✅
   - Рекомендуемая отгрузка: [N] шт ([K] коробок)

Критические позиции:
- [Товар] — 0 остаток, продажи [X] шт/день → СРОЧНАЯ ОТГРУЗКА
```

### Маппинг nm_id ↔ article ↔ ozon_product_id

```sql
-- Cross-reference: WB nm_id → article → Ozon product_id
SELECT DISTINCT ws.nm_id, 
       JSONExtractString(ws.payload, 'supplierArticle') as wb_article,
       JSONExtractString(ws.payload, 'subject') as wb_subject
FROM mp_analytics.raw_wb_sales ws
WHERE ws.nm_id > 0
```
Известные маппинги (проверено 2026-07-05):
| nm_id | article | description | ozon_product_id (Аймо) | ozon_product_id (ИП) |
|-------|---------|-------------|:---------------------:|:--------------------:|
| 299238616 | YR4RL8P03 | Перышко по 3 (300 шт) | 1782628046 | 4073482812 |
| 288504056 | YR4RL8P08 | Перышко по 8 (800 шт) | 1782628040 | 4115547944 |
| 966861763 | YR4RL8P03 | Перышко по 3 (ИП аккаунт) | — | — |

### ⚠️ Известные проблемы

1. **WB Аймо и ИП показывают идентичные продажи** — оба аккаунта могут собирать данные с одного токена. Это влияет на расчёт потребности: фактически данные одного магазина дублируются. При планировании учитывай это.
2. **Ozon stocks без warehouse_id** — `warehouse_id` часто = NULL. Нельзя определить, на каком конкретно складе Ozon лежит товар.
3. **raw_wb_stocks содержит дубликаты** — ReplacingMergeTree хранит версии. Используй `FINAL` или `argMax` для получения актуальной версии.
4. **Нет истории прошлых отгрузок** — в текущей БД нет таблицы отгрузок. Расчёт базируется на скорости продаж и текущих остатках.

---

## Типовые аналитические запросы

### 1. Продажи за период по магазинам
```sql
SELECT 
    a.title AS account,
    sum(s.qty) AS qty,
    round(sum(s.revenue), 0) AS revenue,
    round(sum(s.payout), 0) AS payout
FROM mp_analytics.mrt_sales_daily s
JOIN mp_analytics.dim_account a ON a.account_id = s.account_id
WHERE s.day >= today() - 7
GROUP BY a.title
ORDER BY revenue DESC
```

### 2. Топ товаров по продажам
```sql
SELECT 
    s.product_id,
    d.title AS product_name,
    sum(s.qty) AS sold,
    round(sum(s.revenue), 0) AS revenue
FROM mp_analytics.mrt_sales_daily s
LEFT JOIN mp_analytics.dim_product d 
  ON d.product_id = s.product_id AND d.account_id = s.account_id
WHERE s.day >= today() - 30
  AND s.account_id = 'ozon_aimo'
GROUP BY s.product_id, d.title
ORDER BY revenue DESC
LIMIT 20
```

### 3. Рентабельность по товарам
```sql
SELECT 
    product_name,
    sum(revenue_rub) AS rev,
    sum(profit_rub) AS profit,
    avg(margin_pct) AS margin,
    sum(quantity) AS qty
FROM mp_analytics.mrt_profit_daily
WHERE day >= today() - 30
  AND account_id = 'wb_aimo'
GROUP BY product_name
ORDER BY profit DESC
LIMIT 20
```

### 4. Воронка продаж (конверсия)
```sql
SELECT 
    day AS d,
    sum(views) AS views,
    sum(adds_to_cart) AS cart,
    sum(orders) AS orders,
    round(sum(orders) * 100.0 / nullIf(sum(views), 0), 2) AS cr_order_pct
FROM mp_analytics.mrt_funnel_daily
WHERE day >= today() - 14
  AND account_id = 'wb_aimo'
GROUP BY day ORDER BY day
```

### 5. Товары с критическим остатком
```sql
SELECT 
    sp.product_id,
    sp.product_name,
    sp.latest_stock,
    sp.days_until_stockout,
    sp.reorder_qty
FROM mp_analytics.mrt_supply_planning_daily sp
WHERE sp.day = today()
  AND sp.account_id = 'ozon_aimo'
  AND sp.is_critical = 1
ORDER BY sp.days_until_stockout
```

### 6. Финансы Ozon (доходы/расходы)
```sql
SELECT 
    toDate(operation_ts) AS d,
    type,
    round(sum(amount), 0) AS total
FROM mp_analytics.raw_ozon_finance_ops
WHERE operation_ts >= now() - 30
  AND account_id = 'ozon_aimo'
GROUP BY d, type
ORDER BY d, type
```

### 7. ABC-XYZ анализ
```sql
SELECT 
    a.product_id,
    p.title,
    a.share_pct,
    a.abc_class,
    a.cv_pct,
    a.xyz_class,
    a.daily_mean_qty
FROM mp_analytics.mrt_abc_xyz_analysis a
LEFT JOIN mp_analytics.dim_product p
  ON p.product_id = a.product_id AND p.account_id = a.account_id
WHERE a.account_id = 'ozon_aimo'
  AND a.day = (SELECT max(day) FROM mp_analytics.mrt_abc_xyz_analysis WHERE account_id = 'ozon_aimo')
ORDER BY a.share_pct DESC
```

### 8. P&L по магазину
```sql
SELECT 
    month,
    revenue_rub,
    commission_rub,
    logistics_rub,
    ad_cost_rub,
    gross_profit_rub,
    net_profit_rub,
    margin_pct
FROM mp_analytics.mrt_pnl_monthly
WHERE account_id = 'ozon_aimo'
ORDER BY month DESC
```

### 9. Кросс-платформенная сводка по всем магазинам (Ozon + WB вместе)
```sql
SELECT 
    a.title AS account,
    s.marketplace,
    sum(s.qty) AS qty,
    round(sum(s.revenue), 0) AS revenue
FROM mp_analytics.mrt_sales_daily s
JOIN mp_analytics.dim_account a ON a.account_id = s.account_id
WHERE s.day >= today() - 7
GROUP BY a.title, s.marketplace
ORDER BY revenue DESC
```

### 10. Динамика продаж день ко дню (с LAG)
```sql
WITH daily AS (
    SELECT 
        day,
        'Все магазины' AS account,
        sum(qty) AS qty,
        round(sum(revenue), 0) AS revenue
    FROM mp_analytics.mrt_sales_daily
    WHERE day >= today() - 14
    GROUP BY day
)
SELECT 
    day,
    qty,
    revenue,
    round(revenue - lagInFrame(revenue) OVER (ORDER BY day), 0) AS revenue_change,
    round((revenue - lagInFrame(revenue) OVER (ORDER BY day)) / 
          nullIf(lagInFrame(revenue) OVER (ORDER BY day), 0) * 100, 1) AS revenue_change_pct
FROM daily
ORDER BY day
```

---

## Метрики и формулы

| Метрика | Формула | Где считать |
|---------|---------|-------------|
| **Выручка** | sum(revenue) | mrt_sales_daily |
| **Выплата** | sum(payout) | mrt_sales_daily |
| **Маржа %** | profit / revenue * 100 | mrt_profit_daily |
| **Конверсия в заказ** | orders / views * 100 | mrt_funnel_daily |
| **Средний чек (AOV)** | revenue / qty | mrt_sales_daily |
| **ДРР** (доля рекламы) | ad_cost / revenue * 100 | mrt_ad_performance_daily |
| **ROAS** | revenue / ad_cost | mrt_ad_performance_daily |
| **Дней до дефицита** | stock / avg_daily_sales | mrt_supply_planning_daily |
| **% выкупа** | buyouts / orders * 100 | raw_wb_funnel_daily |

---

## Полная модель расходов (OPEX)

Текущий расчёт `mrt_profit_daily` учитывает **только себестоимость закупа** (COGS). Реальные расходы бизнеса значительно шире.

### Категории расходов (по приоритету внедрения)

| Приоритет | Категория | Тип | Описание | Где брать данные |
|:---------:|-----------|:---:|----------|-----------------|
| P0 | 🏪 **Комиссии маркетплейса** | Variable | Комиссия Ozon/WB за продажу, эквайринг | `/v2/finance/transaction/list` (Ozon), `payout` (должен из API) |
| P0 | 📦 **Логистика до склада МП** (транспортная компания) | Variable | Доставка товара со своего склада на склад Ozon/WB | Вручную / finance_ops |
| P1 | 📦 **Упаковочные материалы** | Variable per-order | Коробки, скотч, стрейч-пленка, зип-пакеты | Вручную: справочник `dim_packaging_cost` |
| P1 | 🔄 **Переупаковка товара** | Variable per-order | Трудозатраты на переупаковку (руб/ед) | Вручную: норматив × ставка |
| P2 | 🏬 **Аренда склада** | Fixed monthly | Ежемесячная аренда складского помещения | Вручную: `fact_opex_monthly` |
| P2 | 📦 **Периодические закупки коробок/расходников** | Periodic | Закупка упаковки оптом | Вручную: разовыми суммами |
| P3 | 📢 **Реклама** | Variable | Расходы на рекламу (уже собирается в `stg_ads_daily`) | Планируется интеграция в P&L |
| P3 | 💳 **Эквайринг** | Variable | Комиссия банка за приём платежей | Через finance_ops |

### Архитектура для полного учёта расходов

**Предлагаемая модель данных:**

```sql
-- Справочник категорий OPEX
CREATE TABLE dim_opex_category (
  opex_id String,
  name String,            -- 'rent', 'packaging', 'transport', 'repackaging', 'consumables'
  type String,            -- 'fixed' / 'variable' / 'periodic'
  unit Nullable(String)   -- 'month', 'order', 'unit'
) ENGINE = ReplacingMergeTree ORDER BY opex_id;

-- Фактические расходы по месяцам (fixed/periodic)
CREATE TABLE fact_opex_monthly (
  month Date,
  opex_id String,
  account_id String,        -- 'ozon_aimo' / 'wb_aimo' / 'all'
  amount_rub Float64,
  comment String,
  updated_at DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
  ORDER BY (month, opex_id, account_id);

-- Нормативы расходов на единицу товара (variable per-order)
CREATE TABLE dim_opex_unit_cost (
  product_article String,   -- Артикул товара
  opex_id String,           -- 'packaging', 'repackaging', 'transport'
  cost_per_unit Float64,    -- Стоимость на единицу товара
  updated_at DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
  ORDER BY (product_article, opex_id);
```

### Куда пойдут расходы в дашборде

```
Выручка (revenue_rub)
  − Комиссии МП          ← из finance_ops / stg_finance_ops
  − Логистика до склада МП ← из fact_opex_monthly или dim_opex_unit_cost
  − Упаковка               ← из dim_opex_unit_cost
  − Переупаковка           ← из dim_opex_unit_cost
  − Себестоимость закупа   ← из dim_product_cost (уже есть)
  ─────────────────────────────────
  = Валовая прибыль
  − Реклама                ← из stg_ads_daily (планируется)
  − Аренда склада          ← из fact_opex_monthly
  − Расходники             ← из fact_opex_monthly
  ─────────────────────────────────
  = Чистая прибыль
```

### Текущий статус (2026-07-05)

| Компонент | Статус | Примечание |
|-----------|--------|------------|
| COGS (себестоимость закупа) | ✅ Работает | Для WB через nm_id, для Ozon через offer_id→product_id |
| Ozon payout (из posting items) | ✅ Исправлен | Больше не равен price: берётся из `financial_data.products.payout` через `sku` |
| WB payout (из sales) | ✅ Исправлен | `forPay` (уже рубли, поле `ppvzForPay` отсутствует в API) |
| Комиссии Ozon (finance_ops) | ✅ Работает | Через `/v3/finance/transaction/list`, type='services' (~324k за июнь) |
| P&L Monthly | ✅ Работает | `mrt_pnl_monthly` заполняется, включает аренду (81 380 ₽/мес) + налог УСН 6% |
| WB комиссии в P&L | ❌ Нет данных | finance_ops нет для WB, нужен отдельный источник |
| Реклама в P&L | ⏳ Данные есть | `stg_ads_daily` собирается, но ad_cost=0. Нужно проверить соединение |
| Упаковка, транспорт | ✅ В себестоимости | Уже включены в `cost_price_rub` (по данным Lingjuan Li) |

---

## Формат ответа

При ответе пользователю:
1. **Понятно укажи период** (за какой промежуток данные)
2. **Разбивай по магазинам** (Озон Аймо, Озон ИП, WB Аймо, WB ИП)
3. **Показывай динамику** (день ко дню, неделя к неделе)
4. **Выделяй аномалии** (резкие падения/росты)
5. **Давай рекомендации** на основе данных

Смотри **references/analytical-example.md** для готовых шаблонов ответов.

Формат:
```
📊 **Отчёт по магазинам за период X**

| Магазин | Шт | Выручка |
|---------|:--:|--------:|
| 🟢 Озон Аймо | N | X ₽ |
| 🔵 Озон ИП | N | X ₽ |
| 🟡 WB Аймо | N | X ₽ |
| 🔴 WB ИП | N | X ₽ |
| **ИТОГО** | N | X ₽ |

📈 Динамика: ...

🔍 Анализ: ...

💡 Рекомендации: ...
```

---

## Ограничения и примечания

### 👤 Workflow для этого пользователя (Андрей Вишня)
Этот пользователь требует строгого порядка работы:
1. **Изучить инструкции** — не действовать "методом тыка". Прочитать все skills и references по теме.
2. **Спланировать** — составить письменный план со всеми шагами, рисками, ответственным.
3. **Привлечь критика + RLN** — план должен быть проверен другими агентами перед исполнением.
4. **Делегировать программисту** — через `delegate_task`, не делать техническую работу самому.
5. **Контролировать** — писать отчёты о прогрессе, ждать подтверждения.
6. **Ключи API передавать через vault** — не хранить в открытом виде, не передавать между агентами напрямую.
7. **Формат ответа** — сжатые таблицы, структурированные данные, чёткие статусы (✅/❌/⏳).

1. **⚠️ Ozon cancelled orders в stg_sales:** Трансформ `ozon_sales_to_stg.sql` вставляет ВСЕ записи из `raw_ozon_posting_items` без фильтрации по статусу отправления. Флаг `is_return` всегда жёстко закодирован как `0`. Отменённые заказы (`status = 'cancelled'`) попадают в `stg_sales` наравне с активными. Чтобы исключить их из отчёта, всегда делай `LEFT JOIN raw_ozon_postings` и фильтруй `WHERE p.status != 'cancelled'`.

1. **⚠️ Ozon cancelled orders в stg_sales:** Трансформ `ozon_sales_to_stg.sql` вставляет ВСЕ записи из `raw_ozon_posting_items` без фильтрации по статусу отправления. Флаг `is_return` всегда жёстко закодирован как `0`. Отменённые заказы (`status = 'cancelled'`) попадают в `stg_sales` наравне с активными. Чтобы исключить их из отчёта, всегда делай `LEFT JOIN raw_ozon_postings` и фильтруй `WHERE p.status != 'cancelled'`.
2. **Ozon payout для недоставленных заказов:** `financial_data.products.payout = 0` для заказов в пути. Парсер падает на `product.price` — так что `payout = price` для всех неотгруженных заказов. Это **не ошибка**, а особенность: Ozon не фиксирует финданные до завершения доставки.
3. **SSH хоста:** `172.17.0.1` может сбрасывать соединения (`Connection reset by peer`). Используй `91.132.57.16` как запасной IP (оба ведут на acetennis.ru).
4. **WB payout:** WB API возвращает `forPay` (уже рубли). Поле `ppvzForPay` ОТСУТСТВУЕТ в ответе API. Парсер НЕ должен делить на 100. Если видишь `payout = price` или аномальные суммы — проверь, какой field использует парсер (нужно `forPay`, не `ppvzForPay`).
5. **Ключи API:** Хранятся в vault (порт 8760, см. `master-keys` skill). Ozon credentials (`OZON_ACCOUNT_1_*`, `OZON_ACCOUNT_2_*`) живут ТОЛЬКО на Docker хосте в `/opt/bormostats/.env`, не в локальном `.env`.
6. **🔐 CH_PASSWORD в локальном `.env` маскирован:** В `/opt/data/bormostats/.env` значение `CH_PASSWORD=***` (замаскировано). Реальный пароль — только на Docker хосте в `/opt/bormostats/.env`. При получении через SSH терминал может обрезать длинные строки с `...` посередине. **Фикс:** используй `base64` для безопасной передачи:
   ```bash
   ssh root@$HOST "cat /opt/bormostats/.env | grep CH_PASSWORD | head -1 | base64"
   # Декодируй: echo 'Q0hfUEFTU1dPUkQ9...' | base64 -d
   ```
   Или читай пароль напрямую в HEREDOC (без переменной в echo):
   ```bash
   ssh root@$HOST bash -s << 'HEREDOC'
   PASSWORD=*** CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2)
   docker exec bormostats-clickhouse-1 clickhouse-client -u analytics_app --password "$PASSWORD" ...
   HEREDOC
   ```
7. **⚠️ dim_product.product_id — String, а в mrt_* — UInt64 (no common type):** При JOIN `mrt_supply_planning_daily` или `mrt_sales_daily` с `dim_product` через `product_id` ClickHouse выдаёт `NO_COMMON_TYPE`. Это потому что в `dim_product` колонка `product_id` имеет тип **String**, а в `mrt_*` — **UInt64**. **Работает** JOIN через `dim_product_cost` (там `product_id UInt64`) или запрос без JOIN с выводом `product_id` как есть. Для получения названий товаров используй `dim_product_cost`:
   ```sql
   SELECT ... FROM mrt_supply_planning_daily sp
   LEFT JOIN mp_analytics.dim_product_cost c 
     ON c.product_id = sp.product_id AND c.marketplace = sp.marketplace
   ```
8. **⚠️ WB Аймо и WB ИП показывают идентичные данные:** На практике `wb_aimo` и `wb_ip` возвращают одинаковые цифры каждый день (кол-во продаж, выручка). Это указывает на то, что оба аккаунта, вероятно, собирают данные с одного API-ключа WB. Проблема известна, требует проверки кредов в сборе данных WB.
9. **Реклама WB:** Собирается через `GET /adv/v3/fullstats`. Данные идут в `raw_wb_ads_daily` → `stg_ads` → `mrt_ads_daily`. Работает с 2026-07-05.
10. **Реклама Ozon:** Расходы уже собираются через `raw_ozon_finance_ops` (CostPerClick = −195 319 ₽). Отдельный Ozon Performance API (OAuth2, асинхронный) пока не интегрирован.
11. **Остатки WB:** API rate limit (429) — собираются с ретраями. Используется `POST /api/analytics/v1/stocks-report/wb-warehouses` (заменил устаревший `/api/v1/supplier/stocks`).
12. **Возвраты (mrt_sales_daily.qty < 0) могут отсутствовать:** Для WB возвраты фиксируются через `is_return` в сырых данных. Для Ozon возвраты — это отдельные отправления со статусом `cancelled` или отдельные posting_items. Если `returns_qty` в `mrt` = 0 для всех магазинов — возможно, данные о возвратах не проходят корректно через ETL.
