#!/usr/bin/env python3
"""Quick test of WB funnel + ads on docker host. Silent output, no token leak."""
import subprocess, json

script = '''
import sys, json
sys.path.insert(0, "/app"); sys.path.insert(0, "/app/workers")
from datetime import date
from collectors.wb.client import WbApiClient
import os

token = os.environ.get("WB_ACCOUNT_2_TOKEN", "")

with WbApiClient(token) as wb:
    # 1) Stocks
    stocks = wb.stocks()
    nms = list(set(s.get("nmId") for s in stocks[:20] if s.get("nmId")))
    print("STOCKS: %d records, %d unique nmIds" % (len(stocks), len(nms)))
    
    # 2) Funnel
    r = wb.funnel_daily(nms[:3], date(2026,7,4), date(2026,7,5))
    total_days = sum(len(item.get("history",[])) for item in r)
    print("FUNNEL: %d products, %d total day-records" % (len(r), total_days))
    if r:
        print("  Sample: nmId=%s, title=%s" % (r[0].get("product",{}).get("nmId","?"), r[0].get("product",{}).get("title","?")[:40]))
    
    # 3) Ads
    camps = wb.advert_list()
    print("ADS: %d campaigns" % len(camps))
    for c in camps[:3]:
        aid = c.get("advertId")
        s = wb.advert_stats([aid], date(2026,7,1), date(2026,7,5))
        print("  Campaign %s: %d stat records" % (aid, len(s) if s else 0))
        if s:
            print("    clicks=%s, cpc=%s, orders=%s" % (s[0].get("clicks","?"), s[0].get("cpc","?"), s[0].get("orders","?")))
    
    # 4) Summary
    print()
    print("ALL OK - WB APIs working")
'''

cmd = [
    "ssh", "-i", "/opt/data/home/.ssh/id_ed25519",
    "-o", "StrictHostKeyChecking=accept-new",
    "root@172.17.0.1",
    "docker exec bormostats-worker-1 python3 -c \"%s\"" % script.replace('"', '\\"')
]

r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
print(r.stdout)
if r.stderr and 'Error' in r.stderr:
    print("STDERR:", r.stderr[:300])
