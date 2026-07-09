#!/usr/bin/env python3
"""Fix WB sales data: recalculate quantity from paymentSaleAmount.

Run: cat fix_wb_sales.py | ssh root@172.17.0.1 \
       "docker exec -i bormostats-worker-1 python3"

The WB sales API returns rows where:
- 'paymentSaleAmount' = actual quantity sold (NOT 'quantity' field!)
- 'forPay' = total payout for ALL units in the row
- 'priceWithDisc' = price per unit
- 'totalPrice' = total customer paid for this row

The parser always stored quantity=1 because 'quantity' field doesn't exist.
This fixes existing data and re-runs the transforms.
"""

import json
import os

import clickhouse_connect

CH_HOST = os.environ.get("CLICKHOUSE_HOST", "bormostats-clickhouse-1")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = os.environ.get("CLICKHOUSE_PASSWORD", "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c")
CH_DB = os.environ.get("CLICKHOUSE_DB", "mp_analytics")

ch = clickhouse_connect.get_client(
    host=CH_HOST, port=CH_PORT, username=CH_USER,
    password=CH_PASSWORD, database=CH_DB,
)

print("=" * 70)
print("WB SALES DATA AUDIT & FIX")
print("=" * 70)

# Step 1: Show current vs real quantities
print("\n[1] CURRENT STATE — quantity vs real paymentSaleAmount")
result = ch.query("""
SELECT 
  account_id,
  toDate(event_ts) AS day,
  count() AS raw_rows,
  sum(quantity) AS stored_qty,
  round(sum(JSONExtractInt(payload, 'paymentSaleAmount'))) AS real_qty,
  round(sum(price_rub)) AS stored_revenue,
  round(sum(payout_rub)) AS stored_payout,
  round(sum(JSONExtractFloat(payload, 'priceWithDisc') * JSONExtractInt(payload, 'paymentSaleAmount'))) AS correct_revenue,
  round(sum(JSONExtractInt(payload, 'totalPrice'))) AS total_price_payload
FROM mp_analytics.raw_wb_sales
WHERE toDate(event_ts) >= '2026-07-06'
GROUP BY account_id, day
ORDER BY account_id, day
""")
print(f"{'Account':<12} {'Day':<12} {'Rows':<6} {'Qty(stored)':<12} {'Qty(real)':<10} {'Rev(stored)':<12} {'Rev(correct)':<13} {'Diff':<10}")
print("-" * 90)
for row in result.result_rows:
    diff = row[7] - row[5] if row[7] and row[5] else 0
    print(f"{str(row[0]):<12} {str(row[1]):<12} {str(row[2]):<6} {str(row[3]):<12} {str(row[4]):<10} {str(round(row[5] or 0, 0)):<12} {str(round(row[7] or 0, 0)):<13} {str(round(diff, 0)):<10}")

# Step 2: Fix raw_wb_sales — update quantity from paymentSaleAmount
print("\n[2] UPDATING raw_wb_sales.quantity = paymentSaleAmount from payload...")
result = ch.query("""
SELECT count() AS total_rows,
       countIf(JSONExtractInt(payload, 'paymentSaleAmount') > 0) AS has_qty,
       countIf(quantity != JSONExtractInt(payload, 'paymentSaleAmount')) AS needs_fix
FROM mp_analytics.raw_wb_sales
WHERE toDate(event_ts) >= '2026-07-01'
""")
for row in result.result_rows:
    print(f"  Total rows since Jul 1: {row[0]}")
    print(f"  Rows with paymentSaleAmount > 0: {row[1]}")
    print(f"  Rows needing quantity fix: {row[2]}")

if result.result_rows and result.result_rows[0][2] > 0:
    # Since ClickHouse ReplacingMergeTree doesn't support UPDATE,
    # we need to INSERT corrected rows with a new version
    print("\n  Fetching rows to fix...")
    rows_to_fix = ch.query("""
    SELECT run_id, account_id, srid, event_ts, last_change_ts,
           nm_id, chrt_id, barcode,
           JSONExtractInt(payload, 'paymentSaleAmount') AS real_qty,
           price_rub, payout_rub, is_return, payload
    FROM mp_analytics.raw_wb_sales
    WHERE toDate(event_ts) >= '2026-07-01'
      AND quantity != JSONExtractInt(payload, 'paymentSaleAmount')
      AND JSONExtractInt(payload, 'paymentSaleAmount') > 0
    """)
    
    print(f"  Found {len(rows_to_fix.result_rows)} rows to fix")
    
    # Insert corrected rows as new versions (ReplacingMergeTree dedup by (srid, account_id))
    batch = []
    for r in rows_to_fix.result_rows:
        # unpack the row
        run_id, account_id, srid, event_ts, last_change_ts, nm_id, chrt_id, barcode, real_qty, price_rub, payout_rub, is_return, payload = r
        if real_qty and real_qty > 0:
            batch.append((
                run_id, account_id, srid, event_ts, last_change_ts,
                nm_id, chrt_id, barcode, real_qty,
                price_rub, payout_rub, is_return, payload
            ))
    
    if batch:
        # Insert with correct quantity
        ch.insert(
            database=CH_DB,
            table="raw_wb_sales",
            data=batch,
            column_names=[
                "run_id", "account_id", "srid", "event_ts", "last_change_ts",
                "nm_id", "chrt_id", "barcode", "quantity",
                "price_rub", "payout_rub", "is_return", "payload",
            ],
        )
        print(f"  ✅ Inserted {len(batch)} corrected rows")
else:
    print("  ✅ All quantities already correct!")

# Step 3: Re-run transform and mart
print("\n[3] RE-RUNNING TRANSFORM (raw_wb_sales → stg_sales)...")
ch.command("""
INSERT INTO mp_analytics.stg_sales
(event_ts, marketplace, account_id, order_id, posting_number, srid,
 product_id, nm_id, ozon_product_id, offer_id,
 qty, price_gross, payout, is_return, last_change_ts, meta_json, ingested_at)
SELECT
  event_ts, 'wb', account_id, srid, NULL, srid,
  toString(nm_id), nm_id, NULL, NULL,
  if(is_return = 1, -toInt32(quantity), toInt32(quantity)) AS qty,
  price_rub, payout_rub, is_return,
  last_change_ts, payload, now()
FROM mp_analytics.raw_wb_sales
WHERE event_ts >= now() - toIntervalDay(14)
  AND quantity > 0
""")
print("  ✅ stg_sales updated (last 14 days)")

# Step 4: Re-build marts
print("\n[4] RE-BUILDING marts...")
ch.command("""
INSERT INTO mp_analytics.mrt_sales_daily
SELECT
  toDate(s.event_ts) AS day, s.marketplace, s.account_id, s.product_id,
  sum(s.qty) AS qty,
  sumIf(s.price_gross * abs(s.qty), s.is_return = 0) AS revenue,
  sum(s.payout) AS payout,
  sumIf(s.qty, s.is_return = 1) AS returns_qty,
  now() AS updated_at
FROM mp_analytics.stg_sales s
WHERE s.event_ts >= now() - toIntervalDay(14)
GROUP BY day, s.marketplace, s.account_id, s.product_id
""")
print("  ✅ mrt_sales_daily rebuilt (last 14 days)")

# Step 5: Verify fix
print("\n[5] VERIFICATION — after fix:")
result = ch.query("""
SELECT 
  account_id, toDate(event_ts) AS day,
  sum(quantity) AS qty_corrected,
  round(sum(price_rub * quantity)) AS revenue_corrected
FROM mp_analytics.raw_wb_sales
WHERE toDate(event_ts) >= '2026-07-06'
GROUP BY account_id, day
ORDER BY account_id, day
""")
print(f"{'Account':<12} {'Day':<12} {'Qty':<10} {'Revenue':<15}")
print("-" * 50)
for row in result.result_rows:
    print(f"{str(row[0]):<12} {str(row[1]):<12} {str(row[2]):<10} {str(round(row[3] or 0, 2)):<15}")

# Also verify via mrt
result2 = ch.query("""
SELECT account_id, day, qty, round(revenue, 2) AS rev, round(payout, 2) AS pay
FROM mp_analytics.mrt_sales_daily
WHERE day >= '2026-07-06'
ORDER BY account_id, day
""")
print(f"\n{'='*70}")
print("MRT_SALES_DAILY (post-fix):")
print(f"{'Account':<12} {'Day':<12} {'Qty':<8} {'Revenue':<14} {'Payout':<14}")
print("-" * 60)
for row in result2.result_rows:
    print(f"{str(row[0]):<12} {str(row[1]):<12} {str(row[2]):<8} {str(row[3]):<14} {str(row[4]):<14}")

print(f"\n{'='*70}")
print("✅ FIX COMPLETE")
print(f"{'='*70}")
