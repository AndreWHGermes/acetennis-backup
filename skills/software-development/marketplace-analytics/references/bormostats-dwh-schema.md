# BormoStats DWH Schema (ClickHouse)

## Overview

BormoStats stores all marketplace data in ClickHouse database `mp_analytics`. The DWH follows a 3-layer architecture:

```
raw_* (API data, raw JSON payloads) → stg_* (staged/normalized) → mrt_* (mart tables for dashboard)
```

Plus dimension tables (`dim_*`) and system tables (`sys_*`).

## Accounts

Accounts are stored with both a `dim_account` table (user-friendly titles) and account IDs used in data tables:

```sql
SELECT * FROM mp_analytics.dim_account;
-- Returns generic defaults like "Ozon default" / "WB default"
```

Actual multi-account IDs used in raw/mrt tables: `wb_aimo`, `wb_ip`, `ozon_aimo`, `ozon_ip`.

## Raw Tables (source API data)

| Table | Source | Key Columns | Notes |
|-------|--------|-------------|-------|
| `raw_wb_sales` | WB Statistics API | `account_id`, `date_from`, `supplierArticle`, `totalPrice` | Per-item sales |
| `raw_wb_orders` | WB Statistics API | `account_id`, `date_from`, `supplierArticle`, `totalPrice` | Per-item orders |
| `raw_wb_stocks` | WB Statistics API | `account_id`, `lastChangeDate`, `quantity` | Stock snapshots |
| `raw_wb_funnel_daily` | WB Analytics API | `account_id`, `day`, `nm_id` | Funnel (views → clicks → add-to-cart → orders) |
| `raw_ozon_postings` | Ozon Seller API `/v2/posting/fbo/list`, `/v3/posting/fbs/list` | `account_id`, `posting_number`, `sku`, `price` | Full posting data |
| `raw_ozon_stocks` | Ozon Seller API `/v2/analytics/stock_on_warehouses` | `account_id`, `sku`, `payload` | Stock levels per warehouse |
| `raw_ozon_finance_ops` | Ozon Finance API `/v3/finance/transaction/list` | `account_id`, `operation_id`, `amount`, `type` | Financial transactions |

### raw_ozon_postings — column details

```sql
DESCRIBE mp_analytics.raw_ozon_postings;
-- ingested_at       DateTime
-- run_id            UUID
-- account_id        LowCardinality(String)
-- posting_number    String
-- status            LowCardinality(String)
-- created_at        DateTime
-- in_process_at     Nullable(DateTime)
-- shipped_at        Nullable(DateTime)
-- delivered_at      Nullable(DateTime)
-- canceled_at       Nullable(DateTime)
-- ozon_warehouse_id Nullable(UInt64)
-- payload           String (JSON)
```

**FBO posting statuses:**
- `awaiting_packaging` — awaiting packaging at Ozon warehouse
- `awaiting_deliver` — awaiting handover to delivery
- `delivering` — in transit to customer
- `delivered` — delivered
- `cancelled` — cancelled

### raw_ozon_stocks — column details

```sql
DESCRIBE mp_analytics.raw_ozon_stocks;
-- ingested_at       DateTime
-- run_id            UUID
-- account_id        LowCardinality(String)
-- sku               UInt64
-- payload           String (JSON)
```

**Payload fields:**
| Field | Type | Description |
|-------|------|-------------|
| `sku` | int | Ozon SKU |
| `warehouse_name` | string | Warehouse (e.g. `КЕМЕРОВО_РФЦ`) |
| `item_code` | string | Offer ID (article) |
| `item_name` | string | Product name |
| `free_to_sell_amount` | int | Available for sale |
| `reserved_amount` | int | Reserved for orders |
| `promised_amount` | int | Promised (in processing, not yet reserved) |

## Staged Tables (normalized)

| Table | Source | Description |
|-------|--------|-------------|
| `stg_sales` | raw_wb_sales + raw_ozon_postings | Normalized sales records |
| `stg_orders` | raw_wb_orders + raw_ozon_postings | Normalized orders |
| `stg_stocks` | raw_wb_stocks + raw_ozon_stocks | Normalized stock |
| `stg_funnel_daily` | raw_wb_funnel_daily | Normalized funnel |
| `stg_finance_ops` | raw_ozon_finance_ops | Normalized finance |
| `stg_ads_daily` | raw_ozon_ads_daily | Advertising data |

## Mart Tables (dashboard data)

| Table | Columns | Description |
|-------|---------|-------------|
| `mrt_sales_daily` | `day`, `marketplace`, `account_id`, `product_id`, `qty`, `revenue`, `payout`, `returns_qty` | Daily sales per product/account |
| `mrt_profit_daily` | `day`, `account_id`, `revenue`, `cost`, `profit`, `margin` | Daily P&L |
| `mrt_stock_daily` | `day`, `account_id`, `product_id`, `quantity`, `reserved` | Daily stock snapshot |
| `mrt_funnel_daily` | `day`, `account_id`, `nm_id`, `views`, `clicks`, `add_to_cart`, `orders` | Daily conversion funnel |
| `mrt_ads_daily` | `day`, `account_id`, `campaign_id`, `spend`, `impressions`, `clicks` | Daily ad performance |
| `mrt_breakeven_daily` | — | Breakeven analysis |
| `mrt_abc_xyz_analysis` | — | ABC/XYZ classification |
| `mrt_pnl_monthly` | — | Monthly P&L |
| `mrt_supply_planning_daily` | `day`, `marketplace`, `account_id`, `product_id`, `product_name`, `avg_sales_7d`, `avg_sales_14d`, `avg_sales_30d`, `latest_stock`, `days_until_stockout`, `reorder_qty`, `is_critical` | Supply planning — stock depletion forecast and replenishment recommendations |

### mrt_supply_planning_daily — column details

```sql
DESCRIBE mp_analytics.mrt_supply_planning_daily;
-- day               Date
-- marketplace       LowCardinality(String)   -- ozon / wb
-- account_id        String                   -- ozon_aimo / wb_ip / ...
-- product_id        UInt64                   -- Ozon SKU or WB nm_id
-- product_name      String                   -- product name
-- avg_sales_7d      Float64                  -- avg daily sales (7 days)
-- avg_sales_14d     Float64                  -- avg daily sales (14 days)
-- avg_sales_30d     Float64                  -- avg daily sales (30 days)
-- latest_stock      Int32                    -- current stock level
-- days_until_stockout Float64                -- days until stock hits 0
-- reorder_qty       UInt32                   -- recommended replenishment qty
-- is_critical       UInt8                    -- 1 = critical, needs restock
```

**Interpretation:**
- `is_critical = 1` → time to order a supply
- `days_until_stockout = 0` → stock exhausted today
- `reorder_qty` → recommended quantity to order (units)
- Updated once daily (after transform + marts tasks)

## Dimension Tables

| Table | Description |
|-------|-------------|
| `dim_account` | Account metadata (title, marketplace, org_id) |
| `dim_product` | Product catalog (marketplace, account_id, product_id, offer_id, sku, name) |
| `dim_product_pim` | PIM data for products |
| `dim_category` | Product categories |
| `dim_brand` | Brands |
| `dim_marketplace` | Marketplace definitions (Ozon, WB) |
| `dim_organization` | Organizations |
| `dim_organization_member` | Organization members |

### dim_product — key fields

```sql
DESCRIBE mp_analytics.dim_product;
-- marketplace       LowCardinality(String)
-- account_id        LowCardinality(String)
-- product_id        UInt64
-- offer_id          String                   -- article code (YR4RL8P03 etc.)
-- sku               UInt64                   -- Ozon SKU
-- name              String                   -- product name
```

**offer_id → product_id mapping (Ozon):**

For Ozon Aimo: `offer_id = YR4RL8P03` → `product_id = 1289329370` (Ozon) or `product_id = 1782628046` (in dim_product).
For WB: `offer_id = YR4RL8P03` → `nm_id = 966861763` (via raw_wb_stocks payload).

## System Tables

| Table | Description |
|-------|-------------|
| `sys_task_runs` | Celery task execution log |
| `sys_watermarks` | Incremental sync watermarks per task/account |
| `sys_schema_migrations` | Schema migration history |
| `sys_audit_log` | Audit log |

## Views

| View | Description |
|------|-------------|
| `v_kpi_sales_30d` | KPI — sales last 30 days |
| `v_kpi_ads_30d` | KPI — ads last 30 days |

## Typical Query Patterns

```sql
-- Sales by account, last N days
SELECT day, account_id, sum(qty), round(sum(revenue), 0) AS rev
FROM mrt_sales_daily
WHERE day >= now() - INTERVAL 7 DAY
GROUP BY day, account_id
ORDER BY day DESC;

-- Top products by revenue
SELECT product_id, sum(qty) AS total_qty, round(sum(revenue), 0) AS total_rev
FROM mrt_sales_daily
WHERE day >= now() - INTERVAL 30 DAY
GROUP BY product_id
ORDER BY total_rev DESC
LIMIT 20;

-- Today's summary (all accounts)
SELECT 
    multiIf(
        marketplace='ozon' AND account_id='ozon_aimo', 'Озон Аймо',
        marketplace='ozon' AND account_id='ozon_ip', 'Озон ИП',
        marketplace='wb' AND account_id='wb_aimo', 'WB Аймо',
        marketplace='wb' AND account_id='wb_ip', 'WB ИП',
        account_id
    ) AS shop,
    sum(qty) AS qty,
    round(sum(revenue), 0) AS revenue_rub
FROM mrt_sales_daily
WHERE day = today()
GROUP BY marketplace, account_id
ORDER BY marketplace, account_id;

-- Check backfill status
SELECT task_name, count() AS runs, max(finished_at) AS last_run
FROM sys_task_runs
WHERE day >= today() - 1
GROUP BY task_name
ORDER BY last_run DESC;

-- Supply planning — critical items
SELECT marketplace, account_id, product_id, product_name, latest_stock, 
       days_until_stockout, reorder_qty
FROM mrt_supply_planning_daily
WHERE day = today() AND is_critical = 1
ORDER BY marketplace, account_id;
```

## Key Notes

- All tables use `ReplacingMergeTree` engine (except `dim_marketplace` = `TinyLog`, `sys_*` = `MergeTree`, views = `View`)
- Data is partitioned by `day`/`toYYYYMM(day)` in most mart tables
- The `updated_at` column defaults to `now()` — no need to set it explicitly
- For ReplacingMergeTree tables, use `FINAL` modifier or `argMax` for latest version: `SELECT ... FROM mrt_sales_daily FINAL WHERE ...`
- **Ozon data collection stall.** If last_update in raw_ozon_postings/raw_ozon_stocks is >2 days old, Ozon data collection has stopped. Check `sys_task_runs` for last ozon task execution. Common cause: auth failure or rate limit.
- **mrt_supply_planning_daily** updates once daily (supply planner). Data for today is available only after transform + marts tasks have run.
