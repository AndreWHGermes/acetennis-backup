"""Trigger fresh data collection and ETL transforms."""
from app.tasks.ozon_collect import ozon_postings_incremental
from app.tasks.ozon_collect import ozon_stocks_snapshot
from app.tasks.wb_collect import wb_sales_incremental
from app.tasks.wb_collect import wb_orders_incremental
from app.tasks.transforms import transform_all_recent
from app.accounts import discover_ozon_accounts, discover_wb_accounts

import json

# 1. Discover accounts
ozon_accounts = discover_ozon_accounts()
wb_accounts = discover_wb_accounts()

print("=== Ozon accounts ===")
for a in ozon_accounts:
    print(f"  {a['id']}: {a['title']}")
print("=== WB accounts ===")
for a in wb_accounts:
    print(f"  {a['id']}: {a['title']}")

# 2. Trigger Ozon collection for each account
print("\n=== Triggering Ozon collection ===")
for a in ozon_accounts:
    print(f"  Collecting {a['id']}...")
    result = ozon_postings_incremental(account_id=a['id'])
    print(f"    Result: {json.dumps(result, ensure_ascii=False)}")

# 3. Trigger WB collection for each account
print("\n=== Triggering WB sales collection ===")
for a in wb_accounts:
    print(f"  Collecting {a['id']}...")
    result = wb_sales_incremental(account_id=a['id'])
    print(f"    Result: {json.dumps(result, ensure_ascii=False)}")

# 4. Run transforms
print("\n=== Running ETL transforms ===")
result = transform_all_recent()
print(f"  Result: {json.dumps(result, ensure_ascii=False)}")

print("\n=== DONE ===")
