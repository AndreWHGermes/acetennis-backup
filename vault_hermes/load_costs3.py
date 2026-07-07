#!/usr/bin/env python3
"""Fix: load costs with proper JSON extraction."""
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

# Step 1: Get Ozon offer_ids
out, _ = ch_query("SELECT DISTINCT offer_id FROM stg_sales WHERE marketplace = 'ozon' AND offer_id != '' ORDER BY offer_id")
ozon_ids = [x.strip() for x in out.split("\n") if x.strip()]
print(f"Ozon: {len(ozon_ids)} products with offer_ids")

# Step 2: Get WB payloads and extract supplierArticle using JSON
out2, _ = ch_query("SELECT nm_id, payload FROM raw_wb_stocks WHERE payload LIKE '%supplierArticle%' GROUP BY nm_id, payload ORDER BY nm_id FORMAT TSV")

wb_pairs = {}
for line in out2.split("\n"):
    if not line.strip() or "\t" not in line:
        continue
    parts = line.split("\t")
    if len(parts) >= 2:
        nm_id = parts[0].strip()
        try:
            payload_str = "\t".join(parts[1:])
            p = json.loads(payload_str)
            sa = p.get("supplierArticle", "")
            if sa:
                wb_pairs[nm_id] = sa
        except:
            continue

print(f"WB: {len(wb_pairs)} products with supplierArticle")
for nm_id, vc in sorted(wb_pairs.items()):
    cost = COSTS.get(vc, "N/A")
    print(f"  nm_id={nm_id} -> vc={vc} -> cost={cost}")

# Step 3: Build ALL inserts as a batch
# Clear old data first
ch_query("TRUNCATE TABLE IF EXISTS dim_product_cost")
print("\nCleared dim_product_cost")

# Build SQL
rows = []
for oid in ozon_ids:
    if oid in COSTS:
        rows.append(f"('ozon', '0', {COSTS[oid]})")
for nm_id, vc in wb_pairs.items():
    if vc in COSTS:
        rows.append(f"('wb', '{nm_id}', {COSTS[vc]})")

if rows:
    sql = "INSERT INTO dim_product_cost (marketplace, product_id, cost_price_rub) VALUES\n" + ",\n".join(rows)
    out3, err3 = ch_query(sql)
    print(f"\nInsert: {len(rows)} rows {'OK' if not err3 else 'ERROR'}")
    if err3:
        print(f"  Error: {err3[:300]}")
else:
    print("No rows to insert!")

# Step 4: Verify
out4, _ = ch_query("SELECT marketplace, count() AS cnt, round(sum(cost_price_rub), 2) AS total FROM dim_product_cost GROUP BY marketplace ORDER BY marketplace FORMAT PrettyCompact")
print(f"\nResult:\n{out4}")

out5, _ = ch_query("SELECT * FROM dim_product_cost ORDER BY cost_price_rub DESC LIMIT 10 FORMAT PrettyCompact")
print(f"\nAll records:\n{out5}")
