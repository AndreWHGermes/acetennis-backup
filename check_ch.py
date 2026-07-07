#!/usr/bin/env python3
"""Quick check of Ozon posting data for price vs payout"""
import urllib.request
import urllib.parse

# Try with default ClickHouse HTTP port
query = """
SELECT 
  count() AS total,
  countIf(isNotNull(payout) AND payout != price) AS diff,
  countIf(isNull(payout) OR payout = price) AS same_or_null,
  countIf(isNull(payout)) AS null_payout,
  countIf(isNotNull(payout) AND payout = price) AS same_payout
FROM raw_ozon_posting_items FINAL
FORMAT TabSeparated
"""

url = "http://172.17.0.1:18123/?query=" + urllib.parse.quote(query)
req = urllib.request.Request(url, method='GET')
try:
    resp = urllib.request.urlopen(req, timeout=10)
    print("Response:", resp.read().decode())
except Exception as e:
    print(f"HTTP Error: {e}")

# Try with auth
try:
    req2 = urllib.request.Request(
        "http://172.17.0.1:18123/?query=" + urllib.parse.quote("SELECT 1 FORMAT TabSeparated"),
        method='GET'
    )
    resp2 = urllib.request.urlopen(req2, timeout=5)
    print("Auth-free works:", resp2.read().decode())
except Exception as e2:
    print(f"Auth-free failed: {e2}")
