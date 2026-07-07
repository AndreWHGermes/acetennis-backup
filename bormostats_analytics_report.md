# BormoStats Marketplace Analytics — Полный отчёт по данным

## 1. ОБЩАЯ АРХИТЕКТУРА

```
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────────┐    ┌───────────────────────┐
│  Сборщики (raw)  │───▶│  Трансформы (stg) │───▶│  Витрины (mrt)       │───▶│  Views / API          │
│  WB API          │    │  stg_sales        │    │  mrt_sales_daily      │    │  v_kpi_sales_30d      │
│  Ozon API        │    │  stg_orders       │    │  mrt_profit_daily     │    │  v_kpi_ads_30d        │
│  Firefox Ext.    │    │  stg_stocks       │    │  mrt_stock_daily      │    │                       │
│  Competition     │    │  stg_funnel_daily │    │  mrt_funnel_daily     │    │                       │
└──────────────────┘    │  stg_ads_daily    │    │  mrt_ads_daily        │    │                       │
                        │  stg_finance_ops  │    │  mrt_pnl_monthly      │    │                       │
                        └──────────────────┘    │  mrt_breakeven_daily  │    │                       │
                                                │  mrt_supply_planning  │    │                       │
                                                │  mrt_abc_xyz_analysis │    │                       │
                                                │  mrt_ad_performance   │    │                       │
                                                └───────────────────────┘    └───────────────────────┘
```

### Слои данных:
- **raw** — сырые данные из API (ReplacingMergeTree по ingested_at)
- **stg** — нормализованные данные (ReplacingMergeTree, материализованный `day`)
- **mrt** — агрегированные витрины (ReplacingMergeTree)
- **dim** — справочники-измерения
- **sys** — системные таблицы (водяные знаки, миграции, логи задач)
- **v_** — вьюхи (материализованные из mrt)

### Аккаунты (продавцы):
| account_id | marketplace | title | org_id |
|-----------|------------|-------|--------|
| wb_aimo | wb | (WB) | default |
| wb_ip | wb | (WB) | default |
| ozon_aimo | ozon | (Ozon) | default |
| ozon_ip | ozon | (Ozon) | default |

**8 продуктов** (5 уникальных):
- WB: nm_id = 288504056, 299238616, 966861763, 995902500
- Ozon: product_id = 0 (Салфетки "Пёрышко"), 0 (Салфетки "Звёздный журавль")

---

## 2. DIMENSIONS (СПРАВОЧНИКИ)

### dim_marketplace
| Колонка | Тип |
|---------|-----|
| marketplace | LowCardinality(String) |
| title | String |

Данные: `wb` → `Wildberries`, `ozon` → `Ozon`

### dim_account
| Колонка | Тип |
|---------|-----|
| account_id | LowCardinality(String) |
| marketplace | LowCardinality(String) |
| title | String |
| created_at | DateTime DEFAULT now() |
| organization_id | LowCardinality(String) DEFAULT 'default' |

**PK:** (marketplace, account_id) — ReplacingMergeTree

### dim_organization
| Колонка | Тип |
|---------|-----|
| organization_id | String |
| name | String |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

**PK:** (organization_id) — ReplacingMergeTree

### dim_organization_member
| Колонка | Тип |
|---------|-----|
| organization_id | LowCardinality(String) |
| user_id | LowCardinality(String) |
| role | Enum8('owner'=1, 'admin'=2, 'manager'=3, 'analyst'=4, 'viewer'=5) |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

### dim_product
| Колонка | Тип |
|---------|-----|
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| product_id | String |
| nm_id | Nullable(UInt64) |
| chrt_id | Nullable(UInt64) |
| sku | Nullable(String) |
| offer_id | Nullable(String) |
| ozon_product_id | Nullable(UInt64) |
| title | Nullable(String) |
| brand | Nullable(String) |
| category | Nullable(String) |
| updated_at | DateTime DEFAULT now() |

**PK:** (marketplace, account_id, product_id, chrt_id) — ReplacingMergeTree

### dim_category (PIM)
| Колонка | Тип |
|---------|-----|
| category_id | String |
| organization_id | LowCardinality(String) |
| name | String |
| parent_id | Nullable(String) |
| path | String DEFAULT '' |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

### dim_brand (PIM)
| Колонка | Тип |
|---------|-----|
| brand_id | String |
| organization_id | LowCardinality(String) |
| name | String |
| description | String DEFAULT '' |
| logo_url | String DEFAULT '' |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

### dim_product_pim (PIM)
| Колонка | Тип |
|---------|-----|
| organization_id | LowCardinality(String) |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| product_id | String |
| title | String DEFAULT '' |
| description | String DEFAULT '' |
| seo_keywords | String DEFAULT '' |
| brand_id | Nullable(String) |
| category_id | Nullable(String) |
| images | Array(String) DEFAULT [] |
| updated_at | DateTime DEFAULT now() |

### dim_product_cost
| Колонка | Тип |
|---------|-----|
| marketplace | LowCardinality(String) |
| product_id | UInt64 |
| cost_price_rub | Float64 |
| updated_at | DateTime DEFAULT now() |

**PK:** (marketplace, product_id) — ReplacingMergeTree

### dim_ad_campaign
| Колонка | Тип |
|---------|-----|
| campaign_id | String |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| title | String |
| status | LowCardinality(String) |
| daily_budget | Nullable(Float64) |
| current_cpm | Nullable(Float64) |
| current_cpc | Nullable(Float64) |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

### dim_ad_rule
| Колонка | Тип |
|---------|-----|
| rule_id | String |
| campaign_id | String |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| target_cpm | Float64 DEFAULT 0 |
| max_cpm | Float64 DEFAULT 0 |
| target_position | UInt8 DEFAULT 0 |
| is_active | UInt8 DEFAULT 1 |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

### dim_price_rule
| Колонка | Тип |
|---------|-----|
| rule_id | String |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| product_id | String |
| min_price | Float64 DEFAULT 0 |
| max_price | Float64 DEFAULT 0 |
| target_margin_percent | Float64 DEFAULT 0 |
| is_active | UInt8 DEFAULT 1 |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

### dim_additional_expense
| Колонка | Тип |
|---------|-----|
| expense_id | String |
| organization_id | LowCardinality(String) |
| category | LowCardinality(String) |
| amount_rub | Float64 |
| month | Date |
| description | String |
| created_at | DateTime DEFAULT now() |
| updated_at | DateTime DEFAULT now() |

### dim_actionable_task
| Колонка | Тип |
|---------|-----|
| task_id | String |
| organization_id | LowCardinality(String) |
| trigger_type | LowCardinality(String) |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| product_id | Nullable(String) |
| campaign_id | Nullable(String) |
| title | String |
| description | String |
| priority | LowCardinality(String) |
| status | LowCardinality(String) DEFAULT 'open' |
| created_at | DateTime DEFAULT now() |
| resolved_at | Nullable(DateTime) |

---

## 3. RAW СЛОЙ (СЫРЫЕ ДАННЫЕ)

### raw_wb_sales — Продажи Wildberries
| Колонка | Тип | Описание |
|---------|-----|----------|
| ingested_at | DateTime | Время загрузки |
| run_id | UUID | ID запуска |
| account_id | LowCardinality(String) | Аккаунт |
| srid | String | ID продажи |
| last_change_ts | DateTime | Время последнего изменения |
| event_ts | DateTime | Время события |
| nm_id | UInt64 | Артикул WB |
| chrt_id | UInt64 | ID размер/характеристика |
| barcode | Nullable(String) | Штрихкод |
| quantity | UInt16 | Кол-во |
| price_rub | Float64 | Цена (forPay/totalPrice/priceWithDisc) |
| payout_rub | Nullable(Float64) | К выплате (ppvzForPay) |
| is_return | UInt8 | Признак возврата |
| payload | String | JSON сырого ответа API |

**PK:** (account_id, srid, nm_id, chrt_id) — ReplacingMergeTree
**Данные:** 120 записей, 2026-07-03 — 2026-07-05
**Парсер:** `wb/parsers.py:parse_sales()` — quantity < 0 = возврат

### raw_wb_orders — Заказы Wildberries
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| srid | String |
| last_change_ts | DateTime |
| event_ts | DateTime |
| nm_id | UInt64 |
| chrt_id | UInt64 |
| quantity | UInt16 |
| price_rub | Float64 |
| payload | String |

**PK:** (account_id, srid, nm_id, chrt_id)
**Данные:** 136 записей, 2026-06-16 — 2026-07-05

### raw_wb_stocks — Остатки Wildberries
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| snapshot_ts | DateTime |
| nm_id | Nullable(UInt64) |
| chrt_id | UInt64 |
| sku | Nullable(String) |
| warehouse_id | Nullable(UInt64) |
| amount | Int32 |
| payload | String |

**PK:** (account_id, snapshot_ts, chrt_id)
**Данные:** 0 записей (сборщик stocks падает с ошибкой)

### raw_wb_funnel_daily — Воронка Wildberries
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| day | Date |
| nm_id | UInt64 |
| open_card_count | UInt64 |
| add_to_cart_count | UInt64 |
| orders_count | UInt64 |
| orders_sum_rub | Float64 |
| buyouts_count | UInt64 |
| buyouts_sum_rub | Float64 |
| cancel_count | UInt64 |
| cancel_sum_rub | Float64 |
| add_to_cart_conv | Float64 |
| cart_to_order_conv | Float64 |
| buyout_percent | Float64 |
| add_to_wishlist | UInt64 |
| currency | LowCardinality(String) |
| payload | String |

**PK:** (account_id, day, nm_id)
**Данные:** 0 записей (сборщик funnel падает с ошибкой)

### raw_ozon_postings — Отправления Ozon
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| posting_number | String |
| status | LowCardinality(String) |
| created_at | DateTime |
| in_process_at | Nullable(DateTime) |
| shipped_at | Nullable(DateTime) |
| delivered_at | Nullable(DateTime) |
| canceled_at | Nullable(DateTime) |
| ozon_warehouse_id | Nullable(UInt64) |
| payload | String |

**PK:** (account_id, posting_number)
**Данные:** 1370 записей, 2026-06-19 — 2026-07-05
**Статусы:** awaiting_packaging(22), awaiting_deliver(21), delivering(240), cancelled(40), delivered(1027)

### raw_ozon_posting_items — Товары в отправлениях Ozon
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| posting_number | String |
| ozon_product_id | UInt64 |
| offer_id | Nullable(String) |
| name | Nullable(String) |
| quantity | UInt16 |
| price | Float64 |
| payout | Nullable(Float64) |
| payload | String |

**PK:** (account_id, posting_number, ozon_product_id)
**Данные:** 1370 записей

### raw_ozon_stocks — Остатки Ozon
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| snapshot_ts | DateTime |
| ozon_product_id | UInt64 |
| offer_id | Nullable(String) |
| warehouse_id | Nullable(UInt64) |
| present | Int32 |
| reserved | Int32 |
| payload | String |

**PK:** (account_id, snapshot_ts, ozon_product_id, warehouse_id)
**Данные:** 0 записей (сборщик stocks падает с ошибкой)

### raw_ozon_finance_ops — Финансовые операции Ozon
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| operation_id | String |
| operation_ts | DateTime |
| type | LowCardinality(String) |
| amount | Float64 |
| currency | LowCardinality(String) |
| payload | String |

**PK:** (account_id, operation_ts, operation_id)
**Данные:** 6969 записей, 2026-06-04 — 2026-07-04
**Типы операций:** orders(2861, +1,077,983р), other(2776, -27,665р), services(400, -324,056р), returns(380, -23,635р), compensation(2, +0.91р)

### raw_ozon_ads_daily — Реклама Ozon
| Колонка | Тип |
|---------|-----|
| ingested_at | DateTime |
| run_id | UUID |
| account_id | LowCardinality(String) |
| day | Date |
| campaign_id | String |
| impressions | UInt64 |
| clicks | UInt64 |
| cost | Float64 |
| orders | UInt64 |
| revenue | Float64 |
| payload | String |

**PK:** (account_id, day, campaign_id)
**Данные:** 0 записей

---

## 4. STAGED СЛОЙ (НОРМАЛИЗОВАННЫЙ)

### stg_sales — Продажи (объединённые)
| Колонка | Тип | Источник |
|---------|-----|----------|
| event_ts | DateTime | raw_wb_sales.event_ts / raw_ozon_posting_items.created_at |
| day | Date MATERIALIZED | toDate(event_ts) |
| marketplace | LowCardinality(String) | 'wb' или 'ozon' |
| account_id | LowCardinality(String) | |
| order_id | String | srid(WB) или posting_number(Ozon) |
| posting_number | Nullable(String) | Только Ozon |
| srid | Nullable(String) | Только WB |
| product_id | String | toString(nm_id)(WB) или toString(ozon_product_id)(Ozon) |
| nm_id | Nullable(UInt64) | WB |
| ozon_product_id | Nullable(UInt64) | Ozon |
| offer_id | Nullable(String) | Ozon |
| qty | Int32 | Отрицательный для возвратов |
| price_gross | Float64 | Цена брутто |
| payout | Nullable(Float64) | К выплате |
| is_return | UInt8 | 1 = возврат |
| last_change_ts | Nullable(DateTime) | |
| meta_json | String | payload |

**PK:** (marketplace, account_id, order_id, product_id, event_ts)
**Данные:** 1457 записей, 2026-06-19 — 2026-07-05, 2 marketplace, 4 account_id

**Бизнес-логика:**
- WB: is_return=1 → qty отрицательный; is_return из `quantity < 0` или `supplierOperName = "возврат"`
- Ozon: JOIN posting_items + postings по posting_number; is_return всегда 0, возвраты в finance_ops
- payout для WB = ppvzForPay, для Ozon = payout из posting_items

### stg_orders — Заказы (объединённые)
| Колонка | Тип |
|---------|-----|
| event_ts | DateTime |
| day | Date MATERIALIZED |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| order_id | String |
| status | LowCardinality(String) |
| product_id | Nullable(String) |
| qty | Nullable(Int32) |
| price_gross | Nullable(Float64) |
| last_change_ts | Nullable(DateTime) |
| meta_json | String |
| ingested_at | DateTime |

**PK:** (marketplace, account_id, order_id, event_ts)
**Данные:** 1440 записей, 2026-06-21 — 2026-07-05

### stg_stocks — Остатки
| Колонка | Тип |
|---------|-----|
| snapshot_ts | DateTime |
| day | Date MATERIALIZED |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| product_id | String |
| nm_id | Nullable(UInt64) |
| ozon_product_id | Nullable(UInt64) |
| offer_id | Nullable(String) |
| warehouse_id | Nullable(UInt64) |
| amount | Int32 |
| reserved | Nullable(Int32) |
| present | Nullable(Int32) |
| meta_json | String |
| ingested_at | DateTime |

**Данные:** 0 записей
**Логика:** WB → amount из raw; Ozon → amount = present - reserved

### stg_funnel_daily — Воронка продаж
| Колонка | Тип |
|---------|-----|
| day | Date |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| product_id | String |
| nm_id | Nullable(UInt64) |
| views | UInt64 |
| adds_to_cart | UInt64 |
| orders | UInt64 |
| orders_sum | Float64 |
| buyouts | UInt64 |
| cancels | UInt64 |
| add_to_cart_conv | Float64 |
| cart_to_order_conv | Float64 |
| buyout_percent | Float64 |
| wishlist | UInt64 |
| currency | LowCardinality(String) |
| meta_json | String |
| ingested_at | DateTime |

**Данные:** 0 записей

### stg_ads_daily — Реклама
| Колонка | Тип |
|---------|-----|
| day | Date |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| campaign_id | String |
| impressions | UInt64 |
| clicks | UInt64 |
| cost | Float64 |
| orders | UInt64 |
| revenue | Float64 |
| meta_json | String |
| ingested_at | DateTime |

**Данные:** 0 записей

### stg_finance_ops — Финансовые операции Ozon
| Колонка | Тип |
|---------|-----|
| operation_ts | DateTime |
| day | Date MATERIALIZED |
| marketplace | LowCardinality(String) |
| account_id | LowCardinality(String) |
| operation_id | String |
| type | LowCardinality(String) |
| amount | Float64 |
| currency | LowCardinality(String) |
| meta_json | String |
| ingested_at | DateTime |

**PK:** (marketplace, account_id, operation_id, operation_ts)
**Данные:** 6419 записей, 2026-06-04 — 2026-07-04
**Типы:** orders(+), other(-), services(-), returns(-), compensation(+)

---

## 5. MART СЛОЙ (ВИТРИНЫ)

### mrt_sales_daily — Продажи по дням
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | |
| marketplace | LowCardinality(String) | |
| account_id | LowCardinality(String) | |
| product_id | String | |
| qty | Int64 | `sum(qty)` |
| revenue | Float64 | `sumIf(price_gross * qty, is_return=0)` |
| payout | Nullable(Float64) | `sum(payout)` |
| returns_qty | Int64 | `sumIf(qty, is_return=1)` |
| updated_at | DateTime | now() |

**Данные:** 40 записей, 2026-07-03 — 2026-07-05, 4 account_id
**Источник:** stg_sales FINAL

### mrt_profit_daily — Прибыль по дням
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | |
| marketplace | LowCardinality(String) | |
| account_id | String | |
| product_id | UInt64 | |
| nm_id | Nullable(UInt64) | |
| ozon_product_id | Nullable(UInt64) | |
| product_name | String | coalesce(anyLast(product.name), '') |
| revenue_rub | Float64 | `sumIf(price_gross, is_return=0)` |
| payout_rub | Float64 | `sumIf(payout, is_return=0)` |
| cost_price_rub | Float64 | last cost price |
| total_cost_rub | Float64 | `non-return qty * cost_price` |
| profit_rub | Float64 | **`payout_rub - total_cost_rub`** |
| margin_pct | Float32 | **`(payout_rub - total_cost) / payout_rub * 100`** |
| quantity | UInt32 | `sumIf(qty, is_return=0)` |
| return_qty | UInt32 | `sumIf(qty, is_return=1)` |

**Данные:** 40 записей
**Источник:** stg_sales + LEFT JOIN dim_product_cost + raw_competitor_products

### mrt_stock_daily — Остатки по дням
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | |
| marketplace | LowCardinality(String) | |
| account_id | LowCardinality(String) | |
| product_id | String | |
| warehouse_id | Nullable(UInt64) | |
| stock_end | Int64 | **`argMax(amount, snapshot_ts)`** |
| updated_at | DateTime | now() |

**Источник:** stg_stocks FINAL

### mrt_funnel_daily — Воронка конверсии
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | |
| marketplace | LowCardinality(String) | |
| account_id | LowCardinality(String) | |
| product_id | String | |
| views | UInt64 | `sum(views)` |
| adds_to_cart | UInt64 | `sum(adds_to_cart)` |
| orders | UInt64 | `sum(orders)` |
| cr_order | Float64 | **`orders / views`** |
| cr_cart | Float64 | **`adds_to_cart / views`** |
| updated_at | DateTime | now() |

### mrt_ads_daily — Реклама
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | |
| marketplace | LowCardinality(String) | |
| account_id | LowCardinality(String) | |
| campaign_id | String | |
| impressions | UInt64 | |
| clicks | UInt64 | |
| cost | Float64 | |
| orders | UInt64 | |
| revenue | Float64 | |
| acos | Float64 | **`cost / revenue (если revenue>0)`** |
| romi | Float64 | **`(revenue - cost) / cost (если cost>0)`** |
| updated_at | DateTime | now() |

### mrt_ad_performance_daily — Детальная реклама
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | |
| marketplace | LowCardinality(String) | |
| account_id | String | |
| campaign_id | String | |
| impressions | UInt64 | |
| clicks | UInt64 | |
| cost_rub | Float64 | |
| orders | UInt64 | |
| revenue_rub | Float64 | |
| drr_pct | Float32 | **`cost / revenue * 100`** (Доля рекламных расходов) |
| roas | Float32 | **`revenue / cost`** (Return On Ad Spend) |
| acos_pct | Float32 | **`cost / revenue * 100`** |
| cpc_rub | Float32 | **`cost / clicks`** |
| cpm_rub | Float32 | **`cost / impressions * 1000`** |
| conversion_pct | Float32 | **`orders / clicks * 100`** |

### mrt_supply_planning_daily — Планирование поставок
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | today() |
| marketplace | LowCardinality(String) | |
| account_id | String | |
| product_id | UInt64 | |
| product_name | String | |
| avg_sales_7d | Float64 | `avg(qty за 7д)` |
| avg_sales_14d | Float64 | `avg(qty за 14д)` |
| avg_sales_30d | Float64 | `avg(qty за 30д)` |
| latest_stock | Int32 | `argMax(amount, snapshot_ts)` |
| days_until_stockout | Float64 | **`stock / avg_sales_14d`** (999 если 0 продаж) |
| reorder_qty | UInt32 | **`ceil(avg_14d * 30 - stock)`** если stock < avg_14d * 21 |
| is_critical | UInt8 | **1 если stock ≤ 0 или days_stockout < 14** |

### mrt_abc_xyz_analysis — ABC/XYZ анализ
| Колонка | Тип | Формула |
|---------|-----|---------|
| day | Date | today() |
| marketplace | LowCardinality(String) | |
| account_id | LowCardinality(String) | |
| product_id | String | |
| revenue_60d | Float64 | `sum(revenue за 60д)` |
| share_pct | Float32 | `revenue_60d / total_revenue` |
| cumulative_share_pct | Float32 | `window sum(share DESC)` |
| abc_class | Enum8 | **A** ≤80%, **B** ≤95%, **C** >95% |
| daily_mean_qty | Float64 | `avg(qty за 60д)` |
| daily_stddev_qty | Float64 | `stddevSamp(qty)` |
| cv_pct | Float32 | **`stddev / mean * 100`** |
| xyz_class | Enum8 | **X** CV<10%, **Y** CV<25%, **Z** ≥25% |

### mrt_pnl_monthly — P&L по месяцам
| Колонка | Тип | Смысл |
|---------|-----|-------|
| month | Date | |
| organization_id | LowCardinality(String) | |
| marketplace | LowCardinality(String) | |
| account_id | LowCardinality(String) | |
| revenue_rub | Float64 | Выручка |
| commission_rub | Float64 | Комиссия маркетплейса |
| logistics_rub | Float64 | Логистика |
| returns_cost_rub | Float64 | Стоимость возвратов |
| gross_profit_rub | Float64 | **revenue - commission - logistics - returns** |
| ad_cost_rub | Float64 | Расходы на рекламу |
| additional_expenses_rub | Float64 | Прочие расходы (dim_additional_expense) |
| operating_profit_rub | Float64 | **gross_profit - ad_cost - additional_expenses** |
| ebitda_rub | Float64 | operating_profit (пока без амортизации) |
| net_profit_rub | Float64 | **ebitda** |
| margin_pct | Float32 | `net_profit / revenue * 100` |

### mrt_breakeven_daily — Точка безубыточности
| Колонка | Тип | Описание |
|---------|-----|----------|
| day | Date | |
| marketplace | LowCardinality(String) | |
| account_id | LowCardinality(String) | |
| product_id | String | |
| current_price | Float64 | |
| cost_price | Float64 | Себестоимость |
| commission_pct | Float32 | % комиссии |
| logistics_rub | Float64 | Стоимость логистики |
| breakeven_price | Float64 | **Минимальная цена без убытка** |
| min_recommended_price | Float64 | breakeven_price + маржа |

---

## 6. VIEWS (ПРЕДСТАВЛЕНИЯ)

### v_kpi_sales_30d — KPI продаж за 30 дней
```sql
SELECT marketplace, account_id,
  sum(revenue) AS revenue_30d,
  sum(qty) AS qty_30d,
  sum(returns_qty) AS returns_30d
FROM mrt_sales_daily
WHERE day >= today() - 30
GROUP BY marketplace, account_id
```

### v_kpi_ads_30d — KPI рекламы за 30 дней
```sql
SELECT marketplace, account_id,
  sum(cost) AS cost_30d,
  sum(revenue) AS revenue_30d,
  if(sum(revenue)=0, 0, sum(cost)/sum(revenue)) AS acos_30d
FROM mrt_ads_daily
WHERE day >= today() - 30
GROUP BY marketplace, account_id
```

---

## 7. СВЯЗИ МЕЖДУ ТАБЛИЦАМИ

```
dim_marketplace ──┐
                  ├── dim_account ──┐
dim_organization ─┘                 │
                                    │
dim_account ────── stg_sales  ── mrt_sales_daily ── v_kpi_sales_30d
                  stg_orders                          
                  stg_stocks ── mrt_stock_daily       
                              ── mrt_supply_planning_daily
                              ── mrt_breakeven_daily
                  
dim_product ────── stg_sales (через product_id)
                  stg_orders
                  stg_stocks
                  
dim_product_cost ─ mrt_profit_daily (через marketplace + product_id)
                  mrt_breakeven_daily

dim_ad_campaign ── stg_ads_daily ── mrt_ads_daily ── v_kpi_ads_30d
                  dim_ad_rule     ── mrt_ad_performance_daily

raw_ozon_finance_ops ── stg_finance_ops ── mrt_pnl_monthly
dim_additional_expense ── mrt_pnl_monthly

mrt_sales_daily ── mrt_abc_xyz_analysis (60д история)
                  mrt_pnl_monthly (месячная аггрегация)

raw_competitor_products ── mrt_profit_daily (для product_name)
                        ── mrt_supply_planning_daily
```

### Ключевые связи (foreign keys):
| Таблица | Поле | Связано с |
|---------|------|-----------|
| Все таблицы | marketplace | dim_marketplace.marketplace |
| Все таблицы | account_id | dim_account.account_id |
| stg_sales | product_id | dim_product.product_id |
| stg_sales | nm_id | dim_product.nm_id |
| stg_sales | ozon_product_id | dim_product.ozon_product_id |
| stg_ads_daily | campaign_id | dim_ad_campaign.campaign_id |
| mrt_profit_daily | marketplace + product_id | dim_product_cost.marketplace + product_id |
| mrt_breakeven_daily | marketplace + product_id | dim_product_cost.marketplace + product_id |

---

## 8. БИЗНЕС-ЛОГИКА МЕТРИК

### Revenue (Выручка)
**Формула:** `sumIf(price_gross * qty, is_return=0)` в mrt_sales_daily
- Считается по цене брутто (без вычета комиссий)
- Возвраты исключены

### Payout (К выплате)
**Формула:** `sum(payout)` в mrt_sales_daily
- WB: ppvzForPay (сколько фактически пришло на расчётный счёт)
- Ozon: payout из posting_items

### Profit (Прибыль)
**Формула:** `payout_rub - total_cost_rub` в mrt_profit_daily
- `payout_rub = sumIf(payout, not return)`
- `total_cost_rub = qty(not return) * cost_price` (себестоимость из dim_product_cost)
- **НЕ учитывает**: комиссии МП, логистику, рекламные расходы, налоги, эквайринг

### Margin (Маржа %)
**Формула:** `profit / payout * 100`

### ACOS (Реклама)
**Формула:** `cost / revenue * 100` (Доля рекламных расходов)

### ROMI (Реклама)
**Формула:** `(revenue - cost) / cost` (Окупаемость рекламы)

### DRR (ДРР)
**Формула:** `cost / revenue * 100` (mrt_ad_performance_daily)

### ROAS
**Формула:** `revenue / cost` (mrt_ad_performance_daily)

### Stockout дней
**Формула:** `stock / avg_sales_14d` (если avg=0 → 999)

### ABC класс
- **A** (80% выручки) — топ
- **B** (15% выручки) — средние
- **C** (5% выручки) — аутсайдеры

### XYZ класс
- **X** (CV < 10%) — стабильный спрос
- **Y** (CV 10-25%) — колеблющийся спрос
- **Z** (CV ≥ 25%) — нестабильный/нулевой спрос

---

## 9. ETL PIPELINE (ПАЙПЛАЙН)

### Порядок исполнения (Celery beat, каждые N минут):
```
1. Сбор WB:
   - wb_orders_incremental → raw_wb_orders
   - wb_sales_incremental → raw_wb_sales
   - wb_stocks_snapshot → raw_wb_stocks (падает!)
   - wb_funnel_roll → raw_wb_funnel_daily (падает!)

2. Сбор Ozon:
   - ozon_postings_incremental → raw_ozon_postings, raw_ozon_posting_items
   - ozon_stocks_snapshot → raw_ozon_stocks (падает!)
   - ozon_ads_daily → raw_ozon_ads_daily
   - ozon_finance_incremental → raw_ozon_finance_ops

3. Трансформация (transform_all_recent, 14д):
   - Очистка stg_sales, stg_orders, stg_stocks, stg_funnel_daily
   - wb_sales_to_stg, wb_orders_to_stg, wb_stocks_to_stg, wb_funnel_to_stg
   - ozon_sales_to_stg, ozon_orders_to_stg, ozon_stocks_to_stg, ozon_ads_to_stg
   - ozon_finance_to_stg (60д для рекламы/финансов)
   - sync_dim_product_wb, sync_dim_product_ozon

4. Витрины (build_marts_recent, 14д):
   - mrt_sales_daily, mrt_stock_daily, mrt_funnel_daily
   - mrt_ads_daily (60д), mrt_profit_daily
   - mrt_supply_planning_daily, mrt_ad_performance_daily (60д)
```

### Системные таблицы:
- **sys_watermarks:** хранит timestamp последнего успешного сбора для каждого source+account
- **sys_task_runs:** лог выполнения задач (success/skipped/failed)
- **sys_schema_migrations:** версии миграций
- **sys_audit_log:** аудит API запросов

---

## 10. СОСТОЯНИЕ ДАННЫХ (текущие проблемы)

| Таблица | Записей | Период | Статус |
|---------|---------|--------|--------|
| raw_ozon_finance_ops | 6,969 | 2026-06-04 — 07-04 | ✅ |
| stg_finance_ops | 6,419 | 2026-06-04 — 07-04 | ✅ |
| stg_sales | 1,457 | 2026-06-19 — 07-05 | ✅ |
| stg_orders | 1,440 | 2026-06-21 — 07-05 | ✅ |
| raw_ozon_postings | 1,370 | 2026-06-19 — 07-05 | ✅ |
| raw_ozon_posting_items | 1,370 | — | ✅ |
| raw_wb_orders | 136 | 2026-06-16 — 07-05 | ✅ |
| raw_wb_sales | 120 | 2026-07-03 — 07-05 | ✅ |
| mrt_sales_daily | 40 | 2026-07-03 — 07-05 | ✅ |
| mrt_profit_daily | 40 | 2026-07-03 — 07-05 | ✅ |
| mrt_supply_planning_daily | 6 | today | ✅ |
| dim_product | 12 | — | ✅ |
| **raw_wb_stocks** | **0** | **—** | ❌ (сборщик падает) |
| **raw_wb_funnel_daily** | **0** | **—** | ❌ (сборщик падает) |
| **raw_ozon_stocks** | **0** | **—** | ❌ (сборщик падает) |
| **raw_ozon_ads_daily** | **0** | **—** | ❌ (сборщик пропущен) |
| mrt_breakeven_daily | 0 | — | ❌ (нет SQL файла) |
| mrt_pnl_monthly | 0 | — | ❌ (нет SQL наполнения) |
| mrt_abc_xyz_analysis | 0 | — | ❌ (нет в build_marts) |
| mrt_funnel_daily | 0 | — | ❌ (нет funnel данных) |
| mrt_ads_daily | 0 | — | ❌ (нет ads данных) |
| dim_product_cost | 0 | — | ❌ (не заполнен) |

### Ключевые проблемы для аналитического агента:
1. **Нет себестоимости** — dim_product_cost пуст → profit/margin считаются некорректно
2. **Нет остатков** — stg_stocks пуст → supply_planning работает с нулями
3. **Нет воронки** — stg_funnel_daily пуст → funnel витрины пусты
4. **Нет рекламы** — stg_ads_daily пуст → ads витрины и views пусты
5. **P&L не считается** — mrt_pnl_monthly не наполняется SQL'ем
6. **ABC/XYZ не считается** — mrt_abc_xyz_analysis не запускается
7. **dim_product_cost не заполняется** — cost_price = 0 для всех продуктов
