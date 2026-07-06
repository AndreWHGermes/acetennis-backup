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
| `raw_ozon_stocks` | Ozon Seller API | `account_id`, `product_id`, `stock` | Stock levels |
| `raw_ozon_finance_ops` | Ozon Finance API `/v3/finance/transaction/list` | `account_id`, `operation_id`, `amount`, `type` | Financial transactions |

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

## Dimension Tables

| Table | Description |
|-------|-------------|
| `dim_account` | Account metadata (title, marketplace, org_id) |
| `dim_product` | Product catalog |
| `dim_product_pim` | PIM data for products |
| `dim_category` | Product categories |
| `dim_brand` | Brands |
| `dim_marketplace` | Marketplace definitions (Ozon, WB) |
| `dim_organization` | Organizations |
| `dim_organization_member` | Organization members |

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
```

## Key Notes

- All tables use `ReplacingMergeTree` engine (except `dim_marketplace` = `TinyLog`, `sys_*` = `MergeTree`, views = `View`)
- Data is partitioned by `day`/`toYYYYMM(day)` in most mart tables
- The `updated_at` column defaults to `now()` — no need to set it explicitly
- For ReplacingMergeTree tables, use `FINAL` modifier or `argMax` for latest version: `SELECT ... FROM mrt_sales_daily FINAL WHERE ...`
