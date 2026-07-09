#!/usr/bin/env python3
"""Fix WB sales quantities in ClickHouse.

The WB API parser stores quantity=1 because the API field is
'paymentSaleAmount' not 'quantity'. This script fixes the data
by re-reading quantity from payload and re-running transforms.

Run: cat this_script.py | ssh root@172.17.0.1 \
       "docker exec -i bormostats-worker-1 python3"
"""

import os
import clickhouse_connect

PASS = "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c"

CH_HOST = os.environ.get("CLICKHOUSE_HOST", "bormostats-clickhouse-1")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = os.environ.get("CLICKHOUSE_PASSWORD", PASS)
CH_DB = os.environ.get("CLICKHOUSE_DB", "mp_analytics")

ch = clickhouse_connect.get_client(
    host=CH_HOST, port=CH_PORT, username=CH_USER,
    password=CH_PASSWORD, database=CH_DB,
)

# Step 1: Fix raw_wb_sales rows that have wrong quantity
ch.command(
    "INSERT INTO mp_analytics.raw_wb_sales "
    "(run_id, account_id, srid, event_ts, last_change_ts, "
    "nm_id, chrt_id, barcode, quantity, "
    "price_rub, payout_rub, is_return, payload) "
    "SELECT "
    "  run_id, account_id, srid, event_ts, last_change_ts, "
    "  nm_id, chrt_id, barcode, "
    "  JSONExtractInt(payload, 'paymentSaleAmount') AS real_qty, "
    "  price_rub, payout_rub, is_return, payload "
    "FROM mp_analytics.raw_wb_sales "
    "WHERE toDate(event_ts) >= today() - 7 "
    "  AND JSONExtractInt(payload, 'paymentSaleAmount') > 0 "
    "  AND quantity != JSONExtractInt(payload, 'paymentSaleAmount') "
    "  AND quantity = 1"
)

fixed_now = ch.query(
    "SELECT count() FROM mp_analytics.raw_wb_sales "
    "WHERE toDate(event_ts) >= today() - 1 "
    "  AND quantity = JSONExtractInt(payload, 'paymentSaleAmount') "
    "  AND quantity > 1"
)
fixed_count = fixed_now.result_rows[0][0] if fixed_now.result_rows else 0

# Step 2: Re-run stg_sales transform (last 7 days)
ch.command(
    "INSERT INTO mp_analytics.stg_sales "
    "(event_ts, marketplace, account_id, order_id, posting_number, srid, "
    " product_id, nm_id, ozon_product_id, offer_id, "
    " qty, price_gross, payout, is_return, last_change_ts, meta_json, ingested_at) "
    "SELECT "
    "  event_ts, 'wb', account_id, srid, NULL, srid, "
    "  toString(nm_id), nm_id, NULL, NULL, "
    "  if(is_return = 1, -toInt32(quantity), toInt32(quantity)) AS qty, "
    "  price_rub, payout_rub, is_return, "
    "  last_change_ts, payload, now() "
    "FROM mp_analytics.raw_wb_sales "
    "WHERE event_ts >= now() - toIntervalDay(7) "
    "  AND quantity > 0"
)

# Step 3: Re-build mrt_sales_daily
ch.command(
    "INSERT INTO mp_analytics.mrt_sales_daily "
    "SELECT "
    "  toDate(s.event_ts) AS day, s.marketplace, s.account_id, s.product_id, "
    "  sum(s.qty) AS qty, "
    "  sumIf(s.price_gross * abs(s.qty), s.is_return = 0) AS revenue, "
    "  sum(s.payout) AS payout, "
    "  sumIf(s.qty, s.is_return = 1) AS returns_qty, "
    "  now() AS updated_at "
    "FROM mp_analytics.stg_sales s "
    "WHERE s.event_ts >= now() - toIntervalDay(7) "
    "GROUP BY day, s.marketplace, s.account_id, s.product_id"
)

summary = ch.query(
    "SELECT account_id, toDate(event_ts) AS day, "
    "       sum(quantity) AS qty, "
    "       round(sum(price_rub * quantity), 0) AS revenue "
    "FROM mp_analytics.raw_wb_sales "
    "WHERE toDate(event_ts) >= today() - 1 "
    "GROUP BY account_id, day "
    "ORDER BY account_id, day"
)

print(f"WB Sales fix run")
print(f"Rows with corrected quantity (paymentSaleAmount): {fixed_count}")
print(f"stg_sales & mrt_sales_daily updated (last 7 days)")
print(f"")
print(f"{'Account':<12} {'Day':<12} {'Qty':<10} {'Revenue':<15}")
print("-" * 50)
for row in summary.result_rows:
    print(f"{str(row[0]):<12} {str(row[1]):<12} {str(row[2]):<10} {str(row[3]):<15}")
