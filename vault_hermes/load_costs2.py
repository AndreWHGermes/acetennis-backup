#!/usr/bin/env python3
"""Load product cost data into ClickHouse dim_product_cost via stdin."""
import subprocess, sys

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

# Get Ozon offer_ids
out, _ = ch_query("SELECT DISTINCT offer_id FROM stg_sales WHERE marketplace = 'ozon' AND offer_id != '' ORDER BY offer_id")
ozon_ids = [x.strip() for x in out.split("\n") if x.strip()]
print(f"Ozon offer_ids ({len(ozon_ids)}): {ozon_ids}")

# Get WB mapping: nm_id -> vendor_code
out2, _ = ch_query("""
SELECT nm_id, extract(payload, '"supplierArticle":"([^"]+)"') AS vc
FROM raw_wb_stocks
WHERE payload LIKE '%supplierArticle%'
  AND nm_id IS NOT NULL
GROUP BY nm_id, vc
ORDER BY nm_id
FORMAT TSV
""")
print(f"WB raw output: {out2[:300]}")

wb_map = {}
for line in out2.split("\n"):
    if not line.strip() or "\t" not in line:
        continue
    parts = line.split("\t")
    nm_id = parts[0].strip()
    vc = parts[1].strip()
    if vc:
        wb_map[nm_id] = vc
print(f"WB mapping ({len(wb_map)}): {wb_map}")

# Build INSERT values
inserts = []
for oid in ozon_ids:
    if oid in COSTS:
        inserts.append("('ozon', 0, %s)" % COSTS[oid])
        print(f"  Ozon: {oid} -> {COSTS[oid]} rub")

for nm_id, vc in sorted(wb_map.items()):
    if vc in COSTS:
        inserts.append("('wb', %s, %s)" % (nm_id, COSTS[vc]))
        print(f"  WB: nm_id={nm_id} -> {vc} -> {COSTS[vc]} rub")

if not inserts:
    print("No records to insert!")
    sys.exit(1)

# Insert
sql = "INSERT INTO dim_product_cost (marketplace, product_id, cost_price_rub) VALUES\n  " + ",\n  ".join(inserts)
print(f"\nInserting {len(inserts)} records...")
out3, err3 = ch_query(sql)
if err3:
    print(f"Error: {err3[:300]}")
else:
    print("Insert OK")

# Verify
out4, _ = ch_query("SELECT marketplace, count() AS cnt, round(sum(cost_price_rub), 2) AS total FROM dim_product_cost GROUP BY marketplace ORDER BY marketplace FORMAT PrettyCompact")
print(f"\nResult:\n{out4}")

# Show any ozon IDs that couldn't be matched
unmatched = [oid for oid in ozon_ids if oid not in COSTS]
if unmatched:
    print(f"\nUnmatched Ozon IDs (no cost data): {unmatched}")
