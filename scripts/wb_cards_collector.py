#!/usr/bin/env python3
"""Collect WB product cards via Content API into ClickHouse.

Run: cat this_script.py | ssh root@172.17.0.1 \
       "docker exec -i bormostats-worker-1 python3"
"""

import json, os
import clickhouse_connect
import httpx
from datetime import datetime, timezone
import uuid

PASS = "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c"
CH_HOST = os.environ.get("CLICKHOUSE_HOST", "bormostats-clickhouse-1")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = PASS
CH_DB = os.environ.get("CLICKHOUSE_DB", "mp_analytics")


def get_account_tokens():
    """Get WB account tokens from env vars."""
    tokens = []
    for i in range(1, 10):
        aid = os.environ.get(f"WB_ACCOUNT_{i}_ID")
        tok = os.environ.get(f"WB_ACCOUNT_{i}_TOKEN")
        if aid and tok:
            tokens.append((aid, tok))
    if not tokens:
        tok = os.environ.get("WB_TOKEN_STATISTICS", "")
        if tok:
            tokens.append(("default", tok))
    return tokens


def fetch_cards(token, limit=100):
    """Fetch product cards from Content API."""
    url = "https://content-api.wildberries.ru/content/v2/get/cards/list"
    headers = {"Authorization": token, "Content-Type": "application/json"}
    body = {"settings": {"cursor": {"limit": limit}}}
    
    all_cards = []
    with httpx.Client(timeout=30, verify=False) as client:
        while True:
            resp = client.post(url, headers=headers, json=body)
            if resp.status_code != 200:
                print(f"  API error: {resp.status_code} {resp.text[:200]}")
                break
            data = resp.json()
            cards = data.get("cards", [])
            if not cards:
                break
            all_cards.extend(cards)
            
            cursor = data.get("cursor", {})
            total = cursor.get("total", 0)
            updated_at = cursor.get("updatedAt", "")
            if len(all_cards) >= total:
                break
            body["settings"]["cursor"]["updatedAt"] = updated_at
    
    return all_cards


def main():
    print(f"=== WB Content API Cards Collector ===")
    print(f"Started: {datetime.now(timezone.utc).isoformat()}")
    
    ch = clickhouse_connect.get_client(
        host=CH_HOST, port=CH_PORT, username=CH_USER,
        password=CH_PASSWORD, database=CH_DB,
    )
    
    tokens = get_account_tokens()
    total_cards = 0
    
    for account_id, token in tokens:
        print(f"\n--- Account: {account_id} ---")
        
        cards = fetch_cards(token)
        if not cards:
            print(f"  No cards found")
            continue
        
        print(f"  Fetched {len(cards)} cards")
        snapshot_ts = datetime.now(timezone.utc)
        rows = []
        
        for card in cards:
            nm_id = card.get("nmID", 0)
            
            # Extract sizes data
            sizes_raw = card.get("sizes", [])
            sizes_clean = []
            for s in sizes_raw:
                sizes_clean.append({
                    "skus": s.get("skus", []),
                    "price_basic": s.get("price", {}).get("basic"),
                    "price_product": s.get("price", {}).get("product"),
                })
            
            rows.append((
                snapshot_ts,
                account_id,
                nm_id,
                card.get("imtID", 0),
                card.get("vendorCode", ""),
                card.get("brand", ""),
                card.get("title", ""),
                card.get("description", ""),
                card.get("subjectName", ""),
                card.get("subjectID", 0),
                json.dumps(card.get("photos", []), ensure_ascii=True),
                json.dumps(card.get("dimensions", {}), ensure_ascii=True),
                json.dumps(card.get("characteristics", []), ensure_ascii=True),
                json.dumps(sizes_clean, ensure_ascii=True),
                json.dumps(card.get("tags", []), ensure_ascii=True),
                card.get("createdAt", ""),
                card.get("updatedAt", ""),
                json.dumps(card, ensure_ascii=True),
            ))
        
        # Insert into ClickHouse
        ch.insert(
            database=CH_DB,
            table="raw_wb_cards",
            data=rows,
            column_names=[
                "snapshot_ts", "account_id", "nm_id", "imt_id",
                "vendor_code", "brand", "title", "description",
                "subject_name", "subject_id",
                "photos", "dimensions", "characteristics", "sizes", "tags",
                "created_at", "updated_at", "payload",
            ],
        )
        print(f"  Inserted {len(rows)} card snapshots")
        total_cards += len(rows)
    
    # Summary
    result = ch.query(
        "SELECT account_id, count() AS cards, max(snapshot_ts) AS last_snap "
        "FROM mp_analytics.raw_wb_cards "
        "WHERE toDate(snapshot_ts) >= today() "
        "GROUP BY account_id"
    )
    print(f"\n{'='*60}")
    print(f"SUMMARY: {total_cards} total card snapshots collected")
    for row in result.result_rows:
        print(f"  {row[0]}: {row[1]} cards (last: {row[2]})")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
