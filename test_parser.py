"""Fix WB parser - use forPay as payout (not incomeID or ppvzForPay)."""
import os

# Set WB_TOKEN_STATISTICS if not present
if not os.environ.get("WB_TOKEN_STATISTICS"):
    token = os.environ.get("WB_ACCOUNT_1_TOKEN", "")
    if token:
        os.environ["WB_TOKEN_STATISTICS"] = token

from collectors.wb.parsers import parse_sales

# Test with a sample WB record
sample = {
    "date": "2026-07-05T11:38:34",
    "forPay": 867.92,
    "totalPrice": 4765,
    "priceWithDisc": 1239,
    "incomeID": 37404123,
    "srid": "test.srid",
    "nmId": 288504056,
    "quantity": 1,
}
rows = parse_sales([sample], run_id="test", account_id="test")
print(f"Test row payout_rub: {rows[0]['payout_rub']} (expected ~867.92)")
print(f"Test row price_rub: {rows[0]['price_rub']} (expected 867.92)")
