#!/usr/bin/env python3
"""Ozon data collector — v2 с правильными endpoint'ами.

Collects: postings (FBS+FBO), stocks (warehouses), finance, analytics.
Stores in ClickHouse raw_ozon_* tables.

Usage: cat this_script.py | ssh root@172.17.0.1 \
       "docker exec -i bormostats-worker-1 python3"
"""

import json, os, clickhouse_connect, httpx
from datetime import datetime, timezone, timedelta
from dateutil import parser as dtparser

PASS = "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c"


def parse_dt(s, fallback=None):
    if not s or not isinstance(s, str):
        return fallback or datetime.now(timezone.utc)
    try:
        return dtparser.parse(s).replace(tzinfo=timezone.utc)
    except:
        return fallback or datetime.now(timezone.utc)
CH_HOST = os.environ.get("CLICKHOUSE_HOST", "bormostats-clickhouse-1")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = PASS
CH_DB = os.environ.get("CLICKHOUSE_DB", "mp_analytics")
BASE = "https://api-seller.ozon.ru"


def get_accounts():
    accounts = []
    for i in range(1, 10):
        aid = os.environ.get(f'OZON_ACCOUNT_{i}_ID')
        cid = os.environ.get(f'OZON_ACCOUNT_{i}_CLIENT_ID')
        key = os.environ.get(f'OZON_ACCOUNT_{i}_API_KEY')
        perf = os.environ.get(f'OZON_ACCOUNT_{i}_PERF_API_KEY', '')
        if aid and cid and key:
            accounts.append((aid, cid, key, perf))
    return accounts


def post(client, path, body, headers, desc=""):
    resp = client.post(f"{BASE}{path}", headers=headers, json=body)
    if resp.status_code != 200:
        print(f"    ⚠️ {desc}: {resp.status_code} {resp.text[:100]}")
        return None
    return resp.json()


def main():
    accounts = get_accounts()
    print(f"Found {len(accounts)} Ozon account(s)\n")
    
    ch = clickhouse_connect.get_client(
        host=CH_HOST, port=CH_PORT, username=CH_USER,
        password=CH_PASSWORD, database=CH_DB,
    )
    
    for aid, cid, key, perf in accounts:
        headers = {"Client-Id": cid, "Api-Key": key, "Content-Type": "application/json"}
        now = datetime.now(timezone.utc)
        since = (now - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        to = now.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        today = now.strftime("%Y-%m-%d")
        week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        
        print(f"=== {aid} ===")
        
        with httpx.Client(timeout=30, verify=False) as client:
            # 1. STOCKS — POST /v2/analytics/stock_on_warehouses
            print("  1. Stocks (warehouses)...")
            data = post(client, "/v2/analytics/stock_on_warehouses",
                       {"limit": 1000}, headers, "stocks")
            if data:
                rows = data.get("result", {}).get("rows", [])
                print(f"     Got {len(rows)} stock records")
                if rows:
                    stock_rows = []
                    for r in rows:
                        stock_rows.append((
                            aid, datetime.now(timezone.utc),
                            r.get("sku", 0), r.get("warehouse_name", ""),
                            r.get("item_code", ""), r.get("item_name", ""),
                            r.get("free_to_sell_amount", 0),
                            r.get("present_amount", 0),
                            r.get("reserved_amount", 0),
                            r.get("promised_amount", 0),
                            json.dumps(r, ensure_ascii=True),
                        ))
                    # Insert in batches
                    for i in range(0, len(stock_rows), 200):
                        batch = stock_rows[i:i+200]
                        ch.insert(table="raw_ozon_stocks_v2", data=batch,
                            column_names=["account_id", "snapshot_ts",
                                "sku", "warehouse_name", "offer_id", "product_name",
                                "free_to_sell", "present", "reserved", "promised", "payload"],
                            database="mp_analytics")
                    print(f"     ✅ Inserted {len(stock_rows)} stock records")
            
            # 2. POSTINGS FBS — POST /v3/posting/fbs/list
            print("  2. FBS Postings...")
            data = post(client, "/v3/posting/fbs/list",
                       {"dir": "ASC", "filter": {"since": since, "to": to, "status": ""},
                        "limit": 100, "translit": False}, headers, "fbs postings")
            if data:
                postings = data.get("result", {}).get("postings", [])
                print(f"     Got {len(postings)} FBS postings")
            
            # 3. POSTINGS FBO — POST /v2/posting/fbo/list
            print("  3. FBO Postings...")
            data = post(client, "/v2/posting/fbo/list",
                       {"dir": "ASC", "filter": {"since": since, "to": to, "status": ""},
                        "limit": 100}, headers, "fbo postings")
            if data:
                result = data.get("result", [])
                if isinstance(result, dict):
                    postings = result.get("postings", [])
                elif isinstance(result, list):
                    postings = result
                else:
                    postings = []
                print(f"     Got {len(postings)} FBO postings")
            
            # 4. FINANCE — POST /v3/finance/transaction/list
            print("  4. Finance...")
            fin_since = (now - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
            data = post(client, "/v3/finance/transaction/list",
                       {"filter": {"date": {"from": fin_since, "to": to}},
                        "page": 1, "page_size": 500}, headers, "finance")
            if data:
                ops = data.get("result", {}).get("operations", [])
                print(f"     Got {len(ops)} operations")
                if ops:
                    fin_rows = []
                    for op in ops:
                        fin_rows.append((
                            aid, str(op.get("operation_id", "")),
                            parse_dt(op.get("operation_date", ""), fallback=datetime.now(timezone.utc)),
                            op.get("operation_type", ""),
                            float(op.get("amount", 0)),
                            op.get("currency_code", ""),
                            json.dumps(op, ensure_ascii=True),
                        ))
                    for i in range(0, len(fin_rows), 500):
                        batch = fin_rows[i:i+500]
                        ch.insert(table="raw_ozon_finance_ops", data=batch,
                            column_names=["account_id", "operation_id", "operation_ts",
                                "type", "amount", "currency", "payload"],
                            database="mp_analytics")
                    print(f"     ✅ Inserted {len(fin_rows)} operations")
            
            # 5. ANALYTICS — POST /v1/analytics/data
            print("  5. Analytics (sales by day)...")
            data = post(client, "/v1/analytics/data", {
                "date_from": week_ago, "date_to": today,
                "metrics": ["ordered_units", "revenue", "returns", "canceled_units"],
                "dimension": ["day", "sku"],
                "limit": 1000,
            }, headers, "analytics")
            if data:
                rows = data.get("result", {}).get("data", [])
                print(f"     Got {len(rows)} analytics rows")
            
            # 6. PRODUCTS — POST /v3/product/list
            print("  6. Products list...")
            data = post(client, "/v3/product/list",
                       {"filter": {"visibility": "ALL"}, "limit": 100}, headers, "products")
            if data:
                items = data.get("result", {}).get("items", [])
                print(f"     Got {len(items)} products")
    
    print(f"\n{'='*50}")
    print(f"✅ Ozon collection complete")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
