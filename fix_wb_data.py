"""Re-collect WB data with fixed parser (monkey-patch)."""
import os, sys, json, time, uuid
from datetime import datetime, UTC, timedelta

# Fix WB_TOKEN_STATISTICS
if not os.environ.get("WB_TOKEN_STATISTICS"):
    os.environ["WB_TOKEN_STATISTICS"] = os.environ.get("WB_ACCOUNT_1_TOKEN", "")

# Monkey-patch the parser BEFORE any wb modules are imported
import collectors.wb.parsers as wb_parsers_module
original_parse = wb_parsers_module.parse_sales

def fixed_parse_sales(records, run_id, account_id):
    """Fixed version: use forPay as payout (ppvzForPay is never returned by WB API)."""
    from collectors.common.time import as_ch_datetime
    from collectors.wb.parsers import _safe_int, _safe_float, _to_datetime
    
    rows = []
    for item in records:
        last_change = _to_datetime(item.get("lastChangeDate") or item.get("lastChangeDt"))
        event_ts = _to_datetime(item.get("date"), default=last_change)
        quantity = _safe_int(item.get("quantity") or item.get("saleQty") or 1, 1)
        is_return = 1 if quantity < 0 or "возврат" in str(item.get("supplierOperName", "")).lower() else 0
        
        # Use forPay as both price AND payout (since WB doesn't return ppvzForPay)
        for_pay = _safe_float(item.get("forPay") or item.get("totalPrice") or item.get("priceWithDisc"))
        
        rows.append({
            "run_id": run_id,
            "account_id": account_id,
            "srid": str(item.get("srid") or item.get("saleID") or item.get("gNumber") or ""),
            "last_change_ts": as_ch_datetime(last_change),
            "event_ts": as_ch_datetime(event_ts),
            "nm_id": _safe_int(item.get("nmId")),
            "chrt_id": _safe_int(item.get("chrtId")),
            "barcode": item.get("barcode"),
            "quantity": abs(quantity),
            "price_rub": for_pay,
            "payout_rub": for_pay,  # Same as price - WB returns net payout
            "is_return": is_return,
            "payload": json.dumps(item, ensure_ascii=True),
        })
    return rows

# Apply monkey-patch
wb_parsers_module.parse_sales = fixed_parse_sales

# Now import the rest
from collectors.wb.client import WbApiClient
from app.utils.runtime import get_ch_client, new_run_context
from app.utils.collection import insert_rows
from app.utils.watermarks import get_watermark, set_watermark

RAW_COLUMNS = [
    "run_id","account_id","srid","last_change_ts","event_ts",
    "nm_id","chrt_id","barcode","quantity","price_rub","payout_rub","is_return","payload"
]

MAX_BACKFILL_DAYS = 14

# Backfill older days with buggy data
ch = get_ch_client()
print("Cleaning old WB data from raw_wb_sales...")
ch.command("ALTER TABLE raw_wb_sales DELETE WHERE toDate(event_ts) >= '2026-07-01'")

wb = WbApiClient(statistics_token=os.environ["WB_TOKEN_STATISTICS"])

total_rows = 0
for aid in ["wb_aimo", "wb_ip"]:
    print(f"\n=== {aid} ===")
    # Collect last 7 days
    for days_ago in range(MAX_BACKFILL_DAYS):
        day = (datetime.now(UTC) - timedelta(days=days_ago)).date()
        try:
            records = wb.sales_for_day(day)
            if records:
                run_id = str(uuid.uuid4())
                rows = fixed_parse_sales(records, run_id=run_id, account_id=aid)
                cnt = insert_rows(ch, "raw_wb_sales", RAW_COLUMNS, rows)
                total_rows += cnt
                if rows:
                    print(f"  {day}: {cnt} rows, sample price={rows[0]['price_rub']}, payout={rows[0]['payout_rub']}")
            time.sleep(0.5)
        except Exception as e:
            print(f"  {day}: ERROR {e}")
            time.sleep(60)  # rate limit backoff

wb.close()
ch.close()

print(f"\nTotal rows inserted: {total_rows}")
print("=== DONE ===")
