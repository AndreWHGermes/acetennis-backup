#!/usr/bin/env python3
"""WB Old API Stocks Collector — runs inside the worker container via pipe.

Usage: cat this_script.py | ssh root@172.17.0.1 \
  "docker exec -i bormostats-worker-1 python3"

Collects stocks from WB old API (GET /api/v1/supplier/stocks)
for all configured accounts and inserts into raw_wb_stocks_old_api.
"""

import json
import os
import time
from datetime import UTC, datetime, timedelta

import httpx
import clickhouse_connect


CH_HOST = os.environ.get("CLICKHOUSE_HOST", "bormostats-clickhouse-1")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = os.environ.get("CLICKHOUSE_PASSWORD", "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c")
CH_DB = os.environ.get("CLICKHOUSE_DB", "mp_analytics")


def get_wb_tokens():
    """Read WB tokens from environment variables."""
    tokens = []

    # Per-account tokens (WB_ACCOUNT_1_ID + WB_ACCOUNT_1_TOKEN, etc.)
    for i in range(1, 10):
        aid = os.environ.get(f"WB_ACCOUNT_{i}_ID")
        token = os.environ.get(f"WB_ACCOUNT_{i}_TOKEN")
        if aid and token:
            tokens.append({"id": aid, "token": token})

    # Fallback: global token
    if not tokens:
        token = os.environ.get("WB_TOKEN_STATISTICS") or os.environ.get("WB_STATISTICS_API_KEY", "")
        if token:
            tokens.append({"id": "default", "token": token})

    return tokens


def collect_stocks_old_api(token):
    """Fetch stocks from old WB API (returns all warehouses with names)."""
    url = "https://statistics-api.wildberries.ru/api/v1/supplier/stocks"
    params = {"dateFrom": (datetime.now(UTC) - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")}
    headers = {"Authorization": token, "Accept": "application/json"}

    try:
        with httpx.Client(timeout=30, verify=False) as client:
            resp = client.get(url, params=params, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                return data if isinstance(data, list) else []
            else:
                print(f"  API error {resp.status_code}: {resp.text[:200]}", flush=True)
                return []
    except Exception as e:
        print(f"  HTTP error: {e}", flush=True)
        return []


def insert_stocks(rows, account_id, ch):
    """Insert stock records into raw_wb_stocks_old_api using clickhouse-connect."""
    if not rows:
        return 0

    snapshot_ts = datetime.now(UTC)
    data = []
    for row in rows:
        data.append((
            snapshot_ts,
            account_id,
            str(row.get("warehouseName", "")),
            str(row.get("supplierArticle", "")),
            int(row.get("nmId", 0)),
            str(row.get("barcode", "") or ""),
            int(row.get("quantity", 0)),
            int(row.get("inWayToClient", 0)),
            int(row.get("inWayFromClient", 0)),
            int(row.get("quantityFull", 0)),
            str(row.get("category", "") or ""),
            str(row.get("subject", "") or ""),
            json.dumps(row, ensure_ascii=True),
        ))

    ch.insert(
        database=CH_DB,
        table="raw_wb_stocks_old_api",
        data=data,
        column_names=[
            "snapshot_ts", "account_id", "warehouse_name", "supplier_article",
            "nm_id", "barcode", "quantity", "in_way_to_client", "in_way_from_client",
            "quantity_full", "category", "subject", "payload",
        ],
    )
    return len(data)


def main():
    print(f"=== WB Old API Stocks Collector === {datetime.now(UTC).isoformat()}", flush=True)

    # Connect to ClickHouse
    ch = clickhouse_connect.get_client(
        host=CH_HOST, port=CH_PORT, username=CH_USER,
        password=CH_PASSWORD, database=CH_DB,
    )
    print(f"✓ Connected to ClickHouse {CH_HOST}:{CH_PORT}/{CH_DB}", flush=True)

    # Get tokens
    tokens = get_wb_tokens()
    print(f"✓ Found {len(tokens)} WB account token(s)", flush=True)

    total_all = 0
    for t in tokens:
        aid = t["id"]
        token = t["token"]
        print(f"\n--- Collecting stocks: {aid} ---", flush=True)

        records = collect_stocks_old_api(token)
        if not records:
            print(f"  No data for {aid}", flush=True)
            continue

        print(f"  Got {len(records)} stock records from API", flush=True)
        inserted = insert_stocks(records, aid, ch)
        print(f"  Inserted {inserted} rows into raw_wb_stocks_old_api", flush=True)
        total_all += inserted
        time.sleep(1.5)  # rate limit

    # Summary
    result = ch.query(
        "SELECT account_id, count() AS stocks, sum(quantity) AS total_qty "
        "FROM mp_analytics.raw_wb_stocks_old_api "
        "WHERE toDate(snapshot_ts) >= today() "
        "GROUP BY account_id ORDER BY account_id"
    )
    print(f"\n{'='*50}", flush=True)
    print(f"Today's stocks summary ({datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}):", flush=True)
    print(f"{'Account':<20} {'Records':<10} {'Total Qty':<10}", flush=True)
    print("-" * 40, flush=True)
    for row in result.result_rows:
        print(f"{str(row[0]):<20} {str(row[1]):<10} {str(row[2]):<10}", flush=True)
    print(f"{'TOTAL':<20} {'':<10} {'':<10}", flush=True)
    print(f"Total inserted this run: {total_all}", flush=True)
    print(f"{'='*50}", flush=True)


if __name__ == "__main__":
    main()
