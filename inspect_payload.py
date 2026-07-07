"""Inspect raw WB payload to understand payout_rub format."""
import sys
import json

# Read the JSON output from clickhouse
line = sys.stdin.read().strip()
parts = line.split("\n")
for part in parts:
    if not part.strip():
        continue
    try:
        row = json.loads(part)
        payload = json.loads(row.get("payload", "{}"))
        
        print("=== WB API RESPONSE FIELDS ===")
        for k, v in list(payload.items()):
            val = str(v)[:100]
            print(f"  {k}: {val}")
        
        # Focus on financial fields
        print("\n=== FINANCIAL FIELDS ===")
        for k, v in payload.items():
            if any(x in k.lower() for x in ["price", "pay", "cost", "comiss", "total", "forpay", "ppvz"]):
                print(f"  {k}: {v}")
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error: {e}")
