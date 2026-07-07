#!/usr/bin/env python3
"""Update Ozon stocks parser for new API format."""
import sys

path = "/opt/bormostats/collectors/ozon/parsers.py"
with open(path) as f:
    content = f.read()

old_start = "def parse_stocks("
idx = content.find(old_start)
next_def = content.find("\ndef ", idx + 10)

new_func = """def parse_stocks(
    records: list[dict[str, Any]],
    run_id: str,
    account_id: str,
    snapshot_ts: datetime,
) -> list[dict[str, Any]]:
    snap = as_ch_datetime(snapshot_ts)
    rows: list[dict[str, Any]] = []
    for item in records:
        # New API format: v2/analytics/stock_on_warehouses
        if "free_to_sell_amount" in item or "sku" in item:
            rows.append(
                {
                    "run_id": run_id,
                    "account_id": account_id,
                    "snapshot_ts": snap,
                    "ozon_product_id": _safe_int(item.get("sku")) or _safe_int(item.get("ozon_product_id")),
                    "offer_id": item.get("item_code") or item.get("offer_id"),
                    "warehouse_id": None,
                    "present": _safe_int(item.get("free_to_sell_amount")),
                    "reserved": _safe_int(item.get("reserved_amount")),
                    "payload": json.dumps(item, ensure_ascii=True),
                }
            )
            continue

        # Legacy format: items with nested stocks
        stocks = item.get("stocks")
        if isinstance(stocks, list) and stocks:
            for stock in stocks:
                rows.append(
                    {
                        "run_id": run_id,
                        "account_id": account_id,
                        "snapshot_ts": snap,
                        "ozon_product_id": _safe_int(item.get("product_id")),
                        "offer_id": item.get("offer_id"),
                        "warehouse_id": _safe_int(stock.get("warehouse_id")) or None,
                        "present": _safe_int(stock.get("present")),
                        "reserved": _safe_int(stock.get("reserved")),
                        "payload": json.dumps({"item": item, "stock": stock}, ensure_ascii=True),
                    }
                )
        else:
            rows.append(
                {
                    "run_id": run_id,
                    "account_id": account_id,
                    "snapshot_ts": snap,
                    "ozon_product_id": _safe_int(item.get("product_id")),
                    "offer_id": item.get("offer_id"),
                    "warehouse_id": _safe_int(item.get("warehouse_id")) or None,
                    "present": _safe_int(item.get("present")),
                    "reserved": _safe_int(item.get("reserved")),
                    "payload": json.dumps(item, ensure_ascii=True),
                }
            )
    return rows

"""

content = content[:idx] + new_func + content[next_def:]

with open(path, "w") as f:
    f.write(content)

print("OK: parse_stocks updated for new API format")
