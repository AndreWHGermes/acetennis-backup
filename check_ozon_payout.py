#!/usr/bin/env python3
"""Check raw Ozon posting data for payout vs price"""
import urllib.request, urllib.parse, json

CH_HOST = "172.17.0.1:18123"
CH_USER = "analytics_app"
CH_PASS = "ch_app_secret_123"

def ch_query(query):
    url = f"http://{CH_HOST}/?user={CH_USER}&password={CH_PASS}&query={urllib.parse.quote(query)}"
    req = urllib.request.Request(url, method='GET')
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        return resp.read().decode()
    except Exception as e:
        return f"ERROR: {e}"

# 1. Check how many rows have payout != price
q1 = """
SELECT 
  count() AS total,
  countIf(isNotNull(payout) AND payout != price) AS diff,
  countIf(isNull(payout)) AS null_payout,
  countIf(isNotNull(payout) AND payout = price) AS same_payout
FROM raw_ozon_posting_items FINAL
FORMAT TabSeparatedWithNames
"""
print("=== Price vs Payout stats ===")
print(ch_query(q1))

# 2. Check a few payloads to see what Ozon API returns
q2 = """
SELECT payload
FROM raw_ozon_posting_items FINAL
LIMIT 1
FORMAT TabSeparated
"""
print("\n=== Sample payload (first row) ===")
payload_raw = ch_query(q2)
print(payload_raw[:2000])

# 3. Check distinct offer_ids
q3 = """
SELECT DISTINCT account_id, count() as cnt
FROM raw_ozon_posting_items FINAL
GROUP BY account_id
FORMAT TabSeparatedWithNames
"""
print("\n=== Accounts ===")
print(ch_query(q3))
