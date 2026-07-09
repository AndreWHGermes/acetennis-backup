#!/usr/bin/env python3
"""Check WB поставки with correct params"""
import json, urllib.request, urllib.error, os

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")
if not wb_token:
    wb_token = os.environ.get("WB_ACCOUNT_1_TOKEN", "")

def wb_api(method, url, body=None, content_type="application/json"):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {wb_token}",
        "Content-Type": content_type
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')
        return {"error": f"HTTP {e.code}: {body[:400]}"}

# Try WB supplies API with various formats
print("=== WB Supplies ===")
# Without params
r = wb_api("GET", "https://marketplace-api.wildberries.ru/api/v3/supplies")
print(f"  no params: {json.dumps(r, ensure_ascii=False)[:400]}")

# With limit param
r = wb_api("GET", "https://marketplace-api.wildberries.ru/api/v3/supplies?limit=10&offset=0")
print(f"  limit=10: {json.dumps(r, ensure_ascii=False)[:400]}")

# Try POST
r = wb_api("POST", "https://marketplace-api.wildberries.ru/api/v3/supplies", {"limit": 10, "offset": 0})
print(f"  POST: {json.dumps(r, ensure_ascii=False)[:400]}")

# Try v2 supplies
r = wb_api("GET", "https://suppliers-api.wildberries.ru/api/v2/supplies?limit=10")
print(f"  suppliers-api v2: {json.dumps(r, ensure_ascii=False)[:400]}")

# Try v1 supplies
for base in ["marketplace-api.wildberries.ru", "suppliers-api.wildberries.ru"]:
    for path in ["/api/v1/supplies", "/api/v2/supplies", "/api/v3/supplies"]:
        r = wb_api("GET", f"https://{base}{path}")
        err = r.get("error","")
        if "200" in err or "400" in err or "401" in err:
            code = err.split(":")[0].split()[-1] if ":" in err else "?"
            print(f"  {base}{path}: {code} {err[:80]}")
        else:
            print(f"  {base}{path}: OK {json.dumps(r, ensure_ascii=False)[:200]}")

print("\nDone.")
