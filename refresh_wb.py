"""Fix WB env vars and run collection."""
import os

# Set WB_TOKEN_STATISTICS from the first numbered account as fallback
if not os.environ.get("WB_TOKEN_STATISTICS"):
    token = os.environ.get("WB_ACCOUNT_1_TOKEN", "")
    if token:
        os.environ["WB_TOKEN_STATISTICS"] = token
    else:
        token = os.environ.get("WB_ACCOUNT_2_TOKEN", "")
        if token:
            os.environ["WB_TOKEN_STATISTICS"] = token

from app.tasks.wb_collect import wb_sales_incremental
from app.tasks.transforms import transform_all_recent
import json

print("=== WB wb_aimo ===")
result = wb_sales_incremental(account_id="wb_aimo")
print(f"  {json.dumps(result, ensure_ascii=False)}")

print("=== WB wb_ip ===")
result = wb_sales_incremental(account_id="wb_ip")
print(f"  {json.dumps(result, ensure_ascii=False)}")

print("=== ETL transforms ===")
result = transform_all_recent()
print(f"  {json.dumps(result, ensure_ascii=False)}")
