#!/usr/bin/env python3
"""Ozon data collector v2 — stocks по складам (правильный API), аналитика, товары со штрихкодами.

Собирает:
1. Остатки по складам (POST /v2/analytics/stock_on_warehouses) — warehouse_name, free_to_sell, promised
2. Продажи по дням/SKU (POST /v1/analytics/data)
3. Каталог товаров со штрихкодами (POST /v3/product/list + /v3/product/info/stocks-info)
4. Постинги FBO/FBS (для истории)
5. Финансовые операции

Автоматически создаёт таблицы через CREATE TABLE IF NOT EXISTS.
Запуск: cat script.py | docker exec -i bormostats-worker-1 python3
"""

import json, os, time
from datetime import datetime, timezone, timedelta
from dateutil import parser as dtparser

import httpx
import clickhouse_connect

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================
PASS = "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c"
CH_HOST = os.environ.get("CLICKHOUSE_HOST", "clickhouse")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = os.environ.get("CLICKHOUSE_PASSWORD", PASS)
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
            accounts.append((aid, cid, key, perf or key))
    return accounts


# ============================================================
# СОЗДАНИЕ ТАБЛИЦ (если ещё нет)
# ============================================================
DDL_STATEMENTS = [
    # 1. Остатки по складам (v2 — правильный endpoint)
    """
    CREATE TABLE IF NOT EXISTS mp_analytics.raw_ozon_stocks_v2
    (
      ingested_at DateTime DEFAULT now(),
      account_id LowCardinality(String),
      snapshot_ts DateTime,
      sku UInt64,
      warehouse_name String,
      offer_id String,
      product_name String,
      free_to_sell Int32 DEFAULT 0,
      present Int32 DEFAULT 0,
      reserved Int32 DEFAULT 0,
      promised Int32 DEFAULT 0,
      payload String
    )
    ENGINE = ReplacingMergeTree(ingested_at)
    PARTITION BY toYYYYMM(snapshot_ts)
    ORDER BY (account_id, snapshot_ts, sku, warehouse_name)
    """,

    # 2. Аналитика продаж по дням/SKU
    """
    CREATE TABLE IF NOT EXISTS mp_analytics.raw_ozon_analytics_daily
    (
      ingested_at DateTime DEFAULT now(),
      account_id LowCardinality(String),
      day Date,
      sku UInt64,
      offer_id String,
      product_name String DEFAULT '',
      ordered_units UInt64 DEFAULT 0,
      revenue Float64 DEFAULT 0,
      returns UInt64 DEFAULT 0,
      canceled_units UInt64 DEFAULT 0,
      adv_spent Float64 DEFAULT 0,
      payload String
    )
    ENGINE = ReplacingMergeTree(ingested_at)
    PARTITION BY toYYYYMM(day)
    ORDER BY (account_id, day, sku)
    """,

    # 3. Каталог товаров со штрихкодами
    """
    CREATE TABLE IF NOT EXISTS mp_analytics.raw_ozon_products
    (
      ingested_at DateTime DEFAULT now(),
      account_id LowCardinality(String),
      product_id UInt64,
      offer_id String,
      name String,
      sku UInt64 DEFAULT 0,
      barcode String DEFAULT '',
      category_id UInt64 DEFAULT 0,
      category_name String DEFAULT '',
      price Float64 DEFAULT 0,
      old_price Float64 DEFAULT 0,
      min_price Float64 DEFAULT 0,
      images String DEFAULT '[]',
      state LowCardinality(String) DEFAULT 'created',
      visibility LowCardinality(String) DEFAULT 'VISIBLE',
      payload String
    )
    ENGINE = ReplacingMergeTree(ingested_at)
    PARTITION BY toYYYYMM(ingested_at)
    ORDER BY (account_id, product_id)
    """,

    # 4. Штрихкоды (у товара может быть >1)
    """
    CREATE TABLE IF NOT EXISTS mp_analytics.raw_ozon_barcodes
    (
      ingested_at DateTime DEFAULT now(),
      account_id LowCardinality(String),
      product_id UInt64,
      offer_id String,
      barcode String,
      is_default UInt8 DEFAULT 0,
      payload String
    )
    ENGINE = ReplacingMergeTree(ingested_at)
    PARTITION BY toYYYYMM(ingested_at)
    ORDER BY (account_id, product_id, barcode)
    """,

    # 5. Задания на складе
    """
    CREATE TABLE IF NOT EXISTS mp_analytics.stg_warehouse_tasks
    (
      ingested_at DateTime DEFAULT now(),
      task_id UUID,
      created_at DateTime,
      marketplace LowCardinality(String),
      account_id LowCardinality(String),
      offer_id String,
      product_name String DEFAULT '',
      barcode String DEFAULT '',
      quantity_required Int32 DEFAULT 0,
      quantity_prepared Int32 DEFAULT 0,
      target_warehouse String DEFAULT '',
      supply_date Date,
      status LowCardinality(String) DEFAULT 'new',
      priority UInt8 DEFAULT 3,
      assigned_to String DEFAULT '',
      notes String DEFAULT '',
      meta_json String DEFAULT '{}'
    )
    ENGINE = ReplacingMergeTree(ingested_at)
    PARTITION BY toYYYYMM(supply_date)
    ORDER BY (marketplace, account_id, supply_date, task_id)
    SETTINGS allow_nullable_key = 1
    """,

    # 6. План поставок
    """
    CREATE TABLE IF NOT EXISTS mp_analytics.stg_supply_plan
    (
      ingested_at DateTime DEFAULT now(),
      plan_id UUID,
      created_at DateTime,
      marketplace LowCardinality(String),
      account_id LowCardinality(String),
      offer_id String,
      barcode String DEFAULT '',
      product_name String DEFAULT '',
      quantity Int32 DEFAULT 0,
      source_warehouse String DEFAULT 'own',
      target_warehouse String DEFAULT '',
      target_city String DEFAULT '',
      planned_date Date,
      deadline_date Date,
      status LowCardinality(String) DEFAULT 'planned',
      auto_generated UInt8 DEFAULT 0,
      task_ids Array(String) DEFAULT [],
      meta_json String DEFAULT '{}'
    )
    ENGINE = ReplacingMergeTree(ingested_at)
    PARTITION BY toYYYYMM(planned_date)
    ORDER BY (marketplace, account_id, planned_date, plan_id)
    SETTINGS allow_nullable_key = 1
    """,
]


def ensure_tables(ch):
    """Создать таблицы, если их ещё нет."""
    for ddl in DDL_STATEMENTS:
        try:
            ch.command(ddl.strip())
        except Exception as e:
            print(f"  ⚠️ Table create warning (may already exist): {e}", flush=True)
    print("  ✅ Tables ensured", flush=True)


# ============================================================
# СБОР ДАННЫХ
# ============================================================

def post(client, path, body, headers, desc=""):
    resp = client.post(f"{BASE}{path}", headers=headers, json=body, timeout=30)
    if resp.status_code != 200:
        print(f"    ⚠️ {desc}: {resp.status_code} {resp.text[:150]}", flush=True)
        return None
    return resp.json()


def collect_stocks(client, headers, ch, account_id):
    """Остатки по складам Ozon — POST /v2/analytics/stock_on_warehouses."""
    now = datetime.now(timezone.utc)
    data = post(client, "/v2/analytics/stock_on_warehouses",
                {"limit": 1000}, headers, "stocks")
    if not data:
        return 0

    rows = data.get("result", {}).get("rows", [])
    if not rows:
        print(f"    Got 0 stock records", flush=True)
        return 0

    stock_rows = []
    for r in rows:
        stock_rows.append((
            account_id, now,
            r.get("sku", 0), r.get("warehouse_name", ""),
            r.get("item_code", ""), r.get("item_name", ""),
            r.get("free_to_sell_amount", 0),
            r.get("present_amount", 0),
            r.get("reserved_amount", 0),
            r.get("promised_amount", 0),
            json.dumps(r, ensure_ascii=True),
        ))

    for i in range(0, len(stock_rows), 500):
        batch = stock_rows[i:i+500]
        ch.insert(table="raw_ozon_stocks_v2", data=batch,
                  column_names=["account_id", "snapshot_ts",
                                "sku", "warehouse_name", "offer_id", "product_name",
                                "free_to_sell", "present", "reserved", "promised", "payload"],
                  database=CH_DB)
    print(f"    ✅ {len(stock_rows)} stock records", flush=True)
    return len(stock_rows)


def collect_analytics(client, headers, ch, account_id):
    """Аналитика продаж по дням/SKU — POST /v1/analytics/data."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    week_ago = (now - timedelta(days=30)).strftime("%Y-%m-%d")  # берём 30 дней для первичной загрузки

    data = post(client, "/v1/analytics/data", {
        "date_from": week_ago, "date_to": today,
        "metrics": ["ordered_units", "revenue", "returns", "canceled_units"],
        "dimension": ["day", "sku"],
        "limit": 5000,
    }, headers, "analytics")
    if not data:
        return 0

    rows = data.get("result", {}).get("data", [])
    if not rows:
        print(f"    Got 0 analytics rows", flush=True)
        return 0

    # Парсим размерности и метрики
    analytics_rows = []
    for row in rows:
        dims = row.get("dimensions", [])
        metrics = row.get("metrics", [])
        if len(dims) < 2 or len(metrics) < 4:
            continue
        day_str = dims[0].get("id", "")[:10]  # "2026-07-01"
        sku = int(dims[1].get("id", 0) or 0)
        if not day_str or not sku:
            continue
        offer_id = dims[1].get("name", "")
        analytics_rows.append((
            account_id, day_str, sku, offer_id,
            int(metrics[0] or 0),      # ordered_units
            float(metrics[1] or 0),     # revenue
            int(metrics[2] or 0),       # returns
            int(metrics[3] or 0),       # canceled_units
            json.dumps(row, ensure_ascii=True),
        ))

    if analytics_rows:
        for i in range(0, len(analytics_rows), 500):
            batch = analytics_rows[i:i+500]
            ch.insert(table="raw_ozon_analytics_daily", data=batch,
                      column_names=["account_id", "day", "sku", "offer_id",
                                    "ordered_units", "revenue", "returns",
                                    "canceled_units", "payload"],
                      database=CH_DB)
    print(f"    ✅ {len(analytics_rows)} analytics rows", flush=True)
    return len(analytics_rows)


def collect_products(client, headers, ch, account_id):
    """Каталог товаров + штрихкоды — POST /v3/product/list + POST /v3/product/info/stocks-info."""
    # 1. Список всех товаров
    all_products = []
    page = 1
    while True:
        data = post(client, "/v3/product/list",
                    {"filter": {"visibility": "ALL"}, "limit": 100, "page": page},
                    headers, "products")
        if not data:
            break
        items = data.get("result", {}).get("items", [])
        if not items:
            break
        all_products.extend(items)
        if len(items) < 100:
            break
        page += 1

    print(f"    Got {len(all_products)} products from API", flush=True)
    if not all_products:
        return 0, 0

    # 2. Получаем штрихкоды через /v3/product/info/stocks-info
    pids = [p["product_id"] for p in all_products if p.get("product_id")]
    barcode_map = {}
    for i in range(0, len(pids), 20):
        chunk = pids[i:i+20]
        data = post(client, "/v3/product/info/stocks-info",
                    {"product_id": chunk}, headers, "barcodes")
        if data:
            items = data.get("result", {}).get("items", data.get("items", []))
            if isinstance(items, list):
                for item in items:
                    pid = item.get("product_id", 0)
                    barcodes = item.get("barcodes", [])
                    if barcodes and isinstance(barcodes, list):
                        barcode_map[pid] = ",".join(str(b) for b in barcodes)

    # 3. Вставляем товары
    prod_rows = []
    barcode_rows = []
    for p in all_products:
        pid = p.get("product_id", 0)
        offer_id = p.get("offer_id", "")
        name = p.get("name", p.get("title", ""))
        sku = p.get("sku", 0)
        barcode = barcode_map.get(pid, "")
        images = p.get("images", [])
        if isinstance(images, list):
            images = json.dumps(images, ensure_ascii=True)
        category_id = p.get("category_id", 0)
        category_name = ""
        price = float(p.get("price", 0) or 0)
        old_price = float(p.get("old_price", 0) or 0)
        min_price = float(p.get("min_price", 0) or 0)
        state = p.get("state", p.get("status", "created"))
        visibility = p.get("visibility", "VISIBLE")

        prod_rows.append((
            account_id, pid, offer_id, name, sku, barcode,
            category_id, category_name,
            price, old_price, min_price,
            images, state, visibility,
            json.dumps(p, ensure_ascii=True),
        ))

        # Штрихкоды отдельно
        if barcode:
            for bc in str(barcode).split(","):
                if bc.strip():
                    barcode_rows.append((
                        account_id, pid, offer_id, bc.strip(), 1 if bc == barcode else 0,
                        json.dumps(p, ensure_ascii=True),
                    ))

    for i in range(0, len(prod_rows), 200):
        batch = prod_rows[i:i+200]
        ch.insert(table="raw_ozon_products", data=batch,
                  column_names=["account_id", "product_id", "offer_id", "name", "sku",
                                "barcode", "category_id", "category_name",
                                "price", "old_price", "min_price",
                                "images", "state", "visibility", "payload"],
                  database=CH_DB)

    if barcode_rows:
        for i in range(0, len(barcode_rows), 200):
            batch = barcode_rows[i:i+200]
            ch.insert(table="raw_ozon_barcodes", data=batch,
                      column_names=["account_id", "product_id", "offer_id",
                                    "barcode", "is_default", "payload"],
                      database=CH_DB)

    print(f"    ✅ {len(prod_rows)} products + {len(barcode_rows)} barcodes", flush=True)
    return len(prod_rows), len(barcode_rows)


def collect_postings(client, headers, ch, account_id):
    """FBO + FBS постинги за последние 2 дня."""
    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    to = now.strftime("%Y-%m-%dT%H:%M:%S.000Z")

    all_postings = []
    for label, path in [("FBO", "/v2/posting/fbo/list"), ("FBS", "/v3/posting/fbs/list")]:
        for status_filter in ["", "delivering", "delivered", "cancelled"]:
            page = 1
            while True:
                body = {
                    "dir": "ASC",
                    "filter": {"since": since, "to": to, "status": status_filter},
                    "limit": 100,
                }
                if label == "FBS":
                    body["page"] = page
                    body["translit"] = False
                else:
                    body["offset"] = (page - 1) * 100

                data = post(client, path, body, headers, f"{label} {status_filter}")
                if not data:
                    break

                result = data.get("result", [])
                if isinstance(result, dict):
                    items = result.get("postings", [])
                elif isinstance(result, list):
                    items = result
                else:
                    items = []

                if not items:
                    break
                all_postings.extend(items)
                if len(items) < 100:
                    break
                page += 1

    print(f"    Got {len(all_postings)} postings", flush=True)

    if not all_postings:
        return 0, 0

    # Дедупликация
    seen = set()
    post_rows = []
    item_rows = []
    for p in all_postings:
        pn = str(p.get("posting_number", ""))
        if not pn or pn in seen:
            continue
        seen.add(pn)

        try:
            ch.insert(table="raw_ozon_postings", data=[(
                account_id, pn,
                p.get("status", ""),
                p.get("created_at", ""),
                p.get("in_process_at", ""),
                p.get("shipment_date", ""),
                p.get("delivering_date", "") or p.get("delivered_at", ""),
                p.get("cancelled_at", "") or p.get("canceled_at", ""),
                int(p.get("warehouse_id", 0) or 0),
                json.dumps(p, ensure_ascii=True),
            )], column_names=[
                "account_id", "posting_number", "status", "created_at",
                "in_process_at", "shipment_date", "delivering_date", "cancelled_at",
                "ozon_warehouse_id", "payload",
            ], database=CH_DB)
        except Exception as e:
            print(f"    ⚠️ Insert error posting {pn}: {e}", flush=True)

        for prod in p.get("products", []):
            raw_price = prod.get("price", 0)
            try:
                price_val = float(str(raw_price).replace(",", "."))
            except:
                price_val = 0
            try:
                ch.insert(table="raw_ozon_posting_items", data=[(
                    account_id, pn, int(prod.get("sku", 0) or 0),
                    prod.get("offer_id", ""), prod.get("name", ""),
                    int(prod.get("quantity", 0) or 0),
                    price_val,
                    float(prod.get("payout", 0) or 0),
                    json.dumps(prod, ensure_ascii=True),
                )], column_names=[
                    "account_id", "posting_number", "ozon_product_id", "offer_id",
                    "name", "quantity", "price", "payout", "payload",
                ], database=CH_DB)
            except Exception as e:
                pass

    print(f"    ✅ {len(seen)} postings + items inserted", flush=True)
    return len(seen)


def collect_finance(client, headers, ch, account_id):
    """Финансовые операции за 7 дней."""
    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    to = now.strftime("%Y-%m-%dT%H:%M:%S.000Z")

    all_ops = []
    page = 1
    while True:
        data = post(client, "/v3/finance/transaction/list", {
            "filter": {"date": {"from": since, "to": to}},
            "page": page, "page_size": 500,
        }, headers, "finance")
        if not data:
            break
        ops = data.get("result", {}).get("operations", [])
        if not ops:
            break
        all_ops.extend(ops)
        if len(ops) < 500:
            break
        page += 1

    print(f"    Got {len(all_ops)} operations", flush=True)
    if not all_ops:
        return 0

    fin_rows = []
    for op in all_ops:
        try:
            op_ts = op.get("operation_date", "")
            if isinstance(op_ts, str) and op_ts:
                try:
                    op_ts = dtparser.parse(op_ts)
                except:
                    op_ts = datetime.now(timezone.utc)
            else:
                op_ts = datetime.now(timezone.utc)

            fin_rows.append((
                account_id, str(op.get("operation_id", "")),
                op_ts, op.get("operation_type", ""),
                float(op.get("amount", 0) or 0),
                op.get("currency_code", "RUB"),
                json.dumps(op, ensure_ascii=True),
            ))
        except:
            pass

    if fin_rows:
        for i in range(0, len(fin_rows), 500):
            batch = fin_rows[i:i+500]
            ch.insert(table="raw_ozon_finance_ops", data=batch,
                      column_names=["account_id", "operation_id", "operation_ts",
                                    "type", "amount", "currency", "payload"],
                      database=CH_DB)
    print(f"    ✅ {len(fin_rows)} operations inserted", flush=True)
    return len(fin_rows)


# ============================================================
# MAIN
# ============================================================

def main():
    start_ts = datetime.now(timezone.utc)
    print(f"\n{'='*60}", flush=True)
    print(f"📊 Ozon Collector v2 — {start_ts.strftime('%Y-%m-%d %H:%M:%S UTC')}", flush=True)
    print(f"{'='*60}", flush=True)

    accounts = get_accounts()
    print(f"Accounts: {len(accounts)}", flush=True)
    if not accounts:
        print("❌ No Ozon accounts configured in env!", flush=True)
        return

    # ClickHouse
    ch = clickhouse_connect.get_client(
        host=CH_HOST, port=CH_PORT, username=CH_USER,
        password=CH_PASSWORD, database=CH_DB,
    )
    print(f"ClickHouse: {CH_HOST}:{CH_PORT}/{CH_DB}", flush=True)

    # Создаём таблицы
    ensure_tables(ch)

    totals = {"stocks": 0, "analytics": 0, "products": 0, "barcodes": 0,
              "postings": 0, "finance": 0}

    for aid, cid, key, perf in accounts:
        headers = {"Client-Id": cid, "Api-Key": key, "Content-Type": "application/json"}
        print(f"\n--- {aid} ---", flush=True)

        with httpx.Client(timeout=30, verify=False) as client:
            print("  1. Stocks (warehouses)...", flush=True)
            totals["stocks"] += collect_stocks(client, headers, ch, aid)

            print("  2. Analytics (sales by day)...", flush=True)
            totals["analytics"] += collect_analytics(client, headers, ch, aid)

            print("  3. Products & Barcodes...", flush=True)
            p, b = collect_products(client, headers, ch, aid)
            totals["products"] += p
            totals["barcodes"] += b

            print("  4. Postings (FBO+FBS)...", flush=True)
            totals["postings"] += collect_postings(client, headers, ch, aid)

            print("  5. Finance...", flush=True)
            totals["finance"] += collect_finance(client, headers, ch, aid)

            time.sleep(1)  # rate limit между аккаунтами

    # Итог
    elapsed = (datetime.now(timezone.utc) - start_ts).total_seconds()
    print(f"\n{'='*60}", flush=True)
    print(f"✅ Ozon v2 collection complete — {elapsed:.1f}s", flush=True)
    print(f"   Stocks:     {totals['stocks']}", flush=True)
    print(f"   Analytics:  {totals['analytics']}", flush=True)
    print(f"   Products:   {totals['products']}", flush=True)
    print(f"   Barcodes:   {totals['barcodes']}", flush=True)
    print(f"   Postings:   {totals['postings']}", flush=True)
    print(f"   Finance:    {totals['finance']}", flush=True)
    print(f"{'='*60}", flush=True)


if __name__ == "__main__":
    main()
