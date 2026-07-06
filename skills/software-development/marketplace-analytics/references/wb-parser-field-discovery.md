# WB Parser Field Discovery (2026-07-05)

## Critical Bug: `ppvzForPay` field does NOT exist in API

The WB parser in BormoStats (`collectors/wb/parsers.py`) had:
```python
"payout_rub": (_safe_float(item.get("ppvzForPay")) or 0.0) / 100.0,
```

**Problem:** The field `ppvzForPay` is NOT returned by the WB Statistics API (`GET /api/v1/supplier/sales`).

### Actual API response structure

The API returns these price-related fields (verified with live token):
```json
{
  "forPay": 360.96,         // ✅ Seller payout after commission (already in RUBLES)
  "totalPrice": 2133,       // ✅ Full retail price
  "priceWithDisc": 512,     // ✅ Price after discount (what customer paid)
  "incomeID": 40302102,     // Warehouse document ID (NOT a payout)
}
```

**`ppvzForPay` is MISSING** from the actual API response. It appears only in documentation for the old deprecated endpoint.

### Correct fix

```python
# price_rub: what the customer actually paid
"price_rub": _safe_float(
    item.get("priceWithDisc") or item.get("totalPrice")  
),
# payout_rub: what the seller receives after commission
"payout_rub": _safe_float(item.get("forPay")) or 0.0,  # Already in RUBLES, no /100!
```

**IMPORTANT:** `forPay` value is already in rubles. Do NOT divide by 100.

### Verification test
```python
from collectors.wb.client import WbApiClient
records = client.sales_for_day(date.today())
item = records[0]
print("forPay:", item.get("forPay"))          # 360.96 (correct payout)
print("ppvzForPay:", item.get("ppvzForPay"))  # MISSING
print("totalPrice:", item.get("totalPrice"))  # 2133
print("priceWithDisc:", item.get("priceWithDisc"))  # 512
```

### Deploying the fix

Container `bormostats-worker-1` has `read_only: true`. Fix options:

1. **Rebuild container:** `docker compose build worker && docker compose up -d worker`
2. **docker cp (may fail on read-only):** `docker cp fixed_parsers.py worker:/app/collectors/wb/parsers.py`
3. **Edit inside container:** `docker exec -u root worker bash -c 'echo "..." > /app/collectors/wb/parsers.py'`

**Recommendation:** Rebuild the image. It ensures the fix persists across restarts.

### Before/After comparison

| Metric | Before (broken) | After (fixed) |
|--------|-----------------|---------------|
| `price_rub` | `forPay` (payout amount, not price) | `priceWithDisc` (actual customer price) |
| `payout_rub` | 0 (`ppvzForPay` missing → 0/100 = 0) | `forPay` (real seller payout in rubles) |
| Fee % in reports | 0% (payout = price) **WRONG** | 8-25% (real marketplace commission) |
| Anomalies | None (silent zero, hard to notice) | None (correct values) |
