#!/usr/bin/env python3
"""Fetch Ozon product IDs via API and update dim_product + dim_product_cost."""
import subprocess, json, sys

SSH_BASE = ["ssh", "-i", "/opt/data/home/.ssh/id_ed25519", "-o", "StrictHostKeyChecking=accept-new", "root@172.17.0.1"]

def ch_query(sql):
    cmd = SSH_BASE + ["docker", "exec", "-i", "bormostats-clickhouse-1", "clickhouse-client", "--database=mp_analytics"]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stdout, stderr = proc.communicate(input=sql, timeout=30)
    return stdout.strip(), stderr.strip()

COSTS = {
    "YR4RL8P": 29.03, "YNR4RL8P": 32.75, "SYDJZ600G": 73.66, "LDHTP4R": 268.61,
    "BOX/7+1": 436.25,
    "YR4RL8P01": 45.90, "YR4RL8P03": 109.28, "YR4RL8P08": 279.95, "YR4RL8P16": 552.83,
    "YNR4RL8P02": 86.24, "YNR4RL8P08": 309.71,
    "LDH4RCZ10R": 736.60, "XZH5RCZ12R": 3223.32,
}

# Step 1: Get Ozon API keys from container env
out, _ = ch_query("SELECT ''")  # just to keep connection alive
print("Step 1: Calling Ozon API to get product IDs...")

# SSH into docker host and run python inside worker container
script = """
import sys, os, json
sys.path.insert(0, '/app'); sys.path.insert(0, '/app/workers')
from collectors.ozon.client import OzonApiClient

ozon_accounts = [
    ("ozon_aimo", os.environ.get("OZON_ACCOUNT_1_CLIENT_ID", ""), os.environ.get("OZON_ACCOUNT_1_API_KEY", "")),
    ("ozon_ip", os.environ.get("OZON_ACCOUNT_2_CLIENT_ID", ""), os.environ.get("OZON_ACCOUNT_2_API_KEY", "")),
]

all_products = {}
for name, cid, key in ozon_accounts:
    if not cid:
        continue
    with OzonApiClient(cid, key) as ozon:
        payload = ozon.http.post("/v2/product/list", headers={
            "Client-Id": cid,
            "Api-Key": key,
            "Content-Type": "application/json",
        }, json_body={
            "filter": {"visibility": "ALL"},
            "limit": 100,
        })
        if isinstance(payload, dict):
            items = payload.get("result", {}).get("items", [])
            products = []
            for item in items:
                oid = item.get("offer_id", "")
                pid = item.get("product_id", 0)
                sku = item.get("sku", 0)
                name2 = item.get("name", "")
                products.append({"offer_id": oid, "product_id": pid, "sku": sku, "name": name2})
            all_products[name] = products
            print(f"  {name}: {len(products)} products loaded")
            for p in products[:5]:
                print(f"    offer_id={p['offer_id']}, product_id={p['product_id']}, sku={p['sku']}")
        else:
            print(f"  {name}: Unexpected response: {str(payload)[:200]}")

print()
print("ALL_PRODUCTS_JSON:" + json.dumps(all_products, ensure_ascii=False))
"""

result = subprocess.run(
    SSH_BASE + ["docker", "exec", "-i", "bormostats-worker-1", "python3", "-c", script],
    capture_output=True, text=True, timeout=60
)
print(result.stdout)
if result.stderr and "Error" in result.stderr:
    print("STDERR:", result.stderr[:500])

# Parse JSON output
if "ALL_PRODUCTS_JSON:" in result.stdout:
    json_str = result.stdout.split("ALL_PRODUCTS_JSON:")[1].strip()
    all_products = json.loads(json_str)
else:
    all_products = {}

# Step 2: Build mapping and update DB
print("\nStep 2: Updating dim_product...")
pid_map = {}  # offer_id -> product_id

for account, products in all_products.items():
    for p in products:
        oid = p.get("offer_id", "")
        pid = p.get("product_id", 0)
        sku = p.get("sku", 0)
        name = p.get("name", "")
        if oid and pid and pid > 0:
            pid_map[oid] = (pid, sku, name)

print(f"Product ID mapping: {len(pid_map)} entries")
for oid, (pid, sku, name) in sorted(pid_map.items()):
    print(f"  {oid} -> product_id={pid}, sku={sku}, name={name[:40]}")

# Update dim_product_cost with correct product_ids
print("\nStep 3: Updating dim_product_cost...")
ch_query("TRUNCATE TABLE IF EXISTS dim_product_cost")

rows = []

# Ozon: use real product_id from API
for oid, (pid, sku, name) in pid_map.items():
    if oid in COSTS:
        rows.append(f"('ozon', {pid}, {COSTS[oid]})")
        print(f"  Ozon: offer_id={oid} -> product_id={pid}, cost={COSTS[oid]}")

# WB: keep existing by nm_id
wb_costs = {"YR4RL8P08": 279.95, "YR4RL8P03": 109.28}
wb_map = {}
out2, _ = ch_query("SELECT nm_id, payload FROM raw_wb_stocks WHERE payload LIKE '%supplierArticle%' GROUP BY nm_id, payload FORMAT TSV")
for line in out2.split("\n"):
    if "\t" not in line:
        continue
    parts = line.split("\t")
    nm_id = parts[0].strip()
    try:
        p = json.loads("\t".join(parts[1:]))
    except:
        continue
    sa = p.get("supplierArticle", "")
    if sa:
        wb_map[nm_id] = sa

for nm_id, vc in sorted(wb_map.items()):
    if vc in COSTS:
        rows.append(f"('wb', {nm_id}, {COSTS[vc]})")
        print(f"  WB: nm_id={nm_id} -> vc={vc}, cost={COSTS[vc]}")

if rows:
    sql = "INSERT INTO dim_product_cost (marketplace, product_id, cost_price_rub) VALUES\n" + ",\n".join(rows)
    out3, err3 = ch_query(sql)
    if err3:
        print(f"Insert error: {err3[:300]}")
    else:
        print(f"\nInserted {len(rows)} records OK")

# Step 4: Verify
out4, _ = ch_query("SELECT marketplace, count() AS cnt, round(sum(cost_price_rub), 2) AS total FROM dim_product_cost GROUP BY marketplace ORDER BY marketplace FORMAT PrettyCompact")
print(f"\nResult:\n{out4}")

out5, _ = ch_query("SELECT * FROM dim_product_cost ORDER BY marketplace, product_id FORMAT PrettyCompact")
print(f"\nAll records:\n{out5}")
