#!/usr/bin/env python3
"""Load product cost data into ClickHouse dim_product_cost."""
import subprocess, sys

SSH = ["ssh", "-i", "/opt/data/home/.ssh/id_ed25519", "-o", "StrictHostKeyChecking=accept-new", "root@172.17.0.1"]

def ch_query(sql):
    cmd = SSH + ["docker", "exec", "-i", "bormostats-clickhouse-1", "clickhouse-client", "--database=mp_analytics", "-q", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return r.stdout.strip(), r.stderr.strip()

# Cost data: vendor_code -> cost_price_rub
COSTS = {
    "YR4RL8P": 29.03, "YNR4RL8P": 32.75, "SYDJZ600G": 73.66, "LDHTP4R": 268.61,
    "BOX/7+1": 436.25,
    "YR4RL8P01": 45.90, "YR4RL8P03": 109.28, "YR4RL8P08": 279.95, "YR4RL8P16": 552.83,
    "YNR4RL8P02": 86.24, "YNR4RL8P08": 309.71,
    "LDH4RCZ10R": 736.60, "XZH5RCZ12R": 3223.32,
}

# Get Ozon offer_ids
out, _ = ch_query("SELECT DISTINCT offer_id FROM stg_sales WHERE marketplace='ozon' AND offer_id IS NOT NULL AND offer_id != ''")
ozon_ids = [x.strip() for x in out.split("\n") if x.strip()]

# Get WB vendor codes from stock payload
out2, _ = ch_query("SELECT DISTINCT extract(payload, '\"supplierArticle\":\"([^\"]+)\"') FROM raw_wb_stocks WHERE payload LIKE '%supplierArticle%'")
wb_codes = [x.strip() for x in out2.split("\n") if x.strip()]

# Get WB nm_ids
out3, _ = ch_query("SELECT DISTINCT nm_id FROM raw_wb_stocks WHERE nm_id IS NOT NULL")
wb_nms = [x.strip() for x in out3.split("\n") if x.strip()]

print(f"Ozon offer_ids: {len(ozon_ids)}")
print(f"WB vendor codes: {len(wb_codes)}")
print(f"WB nm_ids: {len(wb_nms)}")

# Build VALUES for dim_product_cost
# Ozon: product_id = 0, cost by offer_id
# WB: product_id = nm_id, cost by vendor_code from payload
inserts = []
matched = set()

# Ozon inserts
for oid in ozon_ids:
    if oid in COSTS:
        inserts.append(f"('ozon', 0, {COSTS[oid]})")
        matched.add(oid)

# WB inserts - need nm_id -> vendor_code mapping
out4, _ = ch_query("""
SELECT nm_id, extract(payload, '"supplierArticle":"([^"]+)"')
FROM raw_wb_stocks
WHERE payload LIKE '%supplierArticle%'
GROUP BY nm_id, vendor_code
""")
# Actually let me get this differently 
out4, _ = ch_query("SELECT nm_id, extract(payload, '\"supplierArticle\":\"([^\"]+)\"') as vc FROM raw_wb_stocks WHERE payload LIKE '%supplierArticle%' GROUP BY nm_id, vc FORMAT TSV")
for line in out4.split("\n"):
    if not line.strip() or "\t" not in line:
        continue
    parts = line.split("\t")
    nm_id = parts[0].strip()
    vc = parts[1].strip()
    if vc in COSTS:
        inserts.append(f"('wb', {nm_id}, {COSTS[vc]})")
        matched.add(vc)

print(f"\nMatched {len(matched)} vendor codes with costs")
print(f"Records to insert: {len(inserts)}")

# Insert
values_str = ",\n  ".join(inserts)
sql = f"INSERT INTO dim_product_cost (marketplace, product_id, cost_price_rub) VALUES\n  {values_str}"

cmd = SSH + ["docker", "exec", "-i", "bormostats-clickhouse-1", "clickhouse-client", "--database=mp_analytics", "-n"]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
stdout, stderr = proc.communicate(input=sql, timeout=30)
print(f"Insert result: {stdout[:200] if stdout else 'OK'}")
if stderr:
    print(f"Errors: {stderr[:500]}")

# Verify
out5, _ = ch_query("SELECT marketplace, count() as cnt, round(sum(cost_price_rub),2) as total FROM dim_product_cost GROUP BY marketplace ORDER BY marketplace FORMAT PrettyCompact")
print(f"\nResult:\n{out5}")

# Show unmatched
print("\nUnmatched Ozon offer_ids (no cost data):")
for oid in ozon_ids:
    if oid not in COSTS:
        print(f"  {oid}")
