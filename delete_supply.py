#!/usr/bin/env python3
"""Try to delete the accidental WB supply"""
import json, urllib.request, urllib.error, os

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")

def wb_api(method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {wb_token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return {"status": resp.status, "body": json.loads(resp.read().decode("utf-8"))}
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')[:300]
        return {"error": f"HTTP {e.code}: {body}"}

base = "https://marketplace-api.wildberries.ru"

# Check if PATCH works
print("PATCH supply (set name):", json.dumps(wb_api("PATCH", f"{base}/api/v3/supplies/WB-GI-253162860", {"name": "test"}), ensure_ascii=False)[:200])

# Check if DELETE works  
print("DELETE supply:", json.dumps(wb_api("DELETE", f"{base}/api/v3/supplies/WB-GI-253162860"), ensure_ascii=False)[:200])

# Try to close via PUT
print("Close supply:", json.dumps(wb_api("PUT", f"{base}/api/v3/supplies/WB-GI-253162860/close"), ensure_ascii=False)[:200])

print("\nDone.")
