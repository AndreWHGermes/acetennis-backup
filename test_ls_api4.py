#!/usr/bin/env python3
import urllib.request, json, base64

# Read token directly
tok_file = "/opt/data/ls_token.txt"
with open(tok_file) as f:
    t = f.read().strip()

base_url = "https://api.likestats.io"
auth_header = "Bearer " + t

# Test endpoints with POST
tests = [
    ("POST", "v1/wb/product", {"nm_id": 123}),
    ("POST", "v1/wb/search", {"query": "test", "limit": 10}),
    ("POST", "v1/wb/seller", {"seller_id": 123}),
    ("POST", "v1/wb/category", {"category_id": 123}),
    ("POST", "v1/wb/analytic", {"nm_id": 123, "period": 30}),
    ("POST", "v1/wb/analytics", {"nm_id": 123, "period": 30}),
    ("POST", "v1/wb/statistic", {"nm_id": 123}),
    ("POST", "v1/wb/stats", {"nm_id": 123, "date_from": "2026-06-01", "date_to": "2026-07-09"}),
    ("POST", "v1/wb/competitor", {"seller_id": 123}),
    ("POST", "v1/wb/detail", {"nm_id": 123}),
    ("POST", "v1/wb/info", {"nm_id": 123}),
]

for method, path, data in tests:
    url = "{}/{}".format(base_url, path)
    body = json.dumps(data).encode()
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", auth_header)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            resp = r.read().decode()[:300]
            print("{} {} -> {} {}".format(method, path, r.status, resp))
    except urllib.error.HTTPError as e:
        resp = e.read().decode()[:200] if e.fp else str(e)
        print("{} {} -> {} {}".format(method, path, e.code, resp))
    except Exception as e:
        print("{} {} -> ERROR: {}".format(method, path, e))
