# BormoStats Data Operations — Manual Trigger & Verification Runbook

## Overview

This reference covers **post-deployment data operations**: manually triggering data collection, verifying that data flows end-to-end, and diagnosing common issues. Use these patterns when data isn't appearing in the dashboard or when the user wants immediate data (not waiting for the schedule).

## Prerequisites

- Worker container is running and healthy
- Worker listens on ALL queues (`-Q etl,wb,ozon,competitor,automation`)
- Accounts are configured in `.env` (confirmed via `discover_ozon_accounts()`/`discover_wb_accounts()`)
- All SSH commands run via `ssh -i ~/.ssh/id_ed25519 root@172.17.0.1`

---

## 1. Diagnose Current State

### Check Worker Logs for Recent Activity
```bash
# Last 30 lines
docker logs bormostats-worker-1 --tail 30 2>&1

# Filter by task type
docker logs bormostats-worker-1 2>&1 | grep -E "received|succeeded|failed|error"

# Filter by marketplace
docker logs bormostats-worker-1 2>&1 | grep -E "wb_sales|wb_orders|wb_stocks|ozon_postings|ozon_finance|ozon_ads"
```

### Check Data Counts in ClickHouse
```sql
-- Raw tables (API source data)
SELECT count() FROM mp_analytics.raw_wb_sales;
SELECT count() FROM mp_analytics.raw_wb_orders;
SELECT count() FROM mp_analytics.raw_wb_stocks;
SELECT count() FROM mp_analytics.raw_wb_funnel_daily;
SELECT count() FROM mp_analytics.raw_ozon_postings;
SELECT count() FROM mp_analytics.raw_ozon_stocks;
SELECT count() FROM mp_analytics.raw_ozon_finance_ops;
SELECT count() FROM mp_analytics.raw_ozon_ads_daily;

-- Staged tables (transformed)
SELECT count() FROM mp_analytics.stg_sales;
SELECT count() FROM mp_analytics.stg_orders;
SELECT count() FROM mp_analytics.stg_stocks;

-- Mart tables (dashboard source)
SELECT count() FROM mp_analytics.mrt_sales_daily;
SELECT count() FROM mp_analytics.mrt_profit_daily;
SELECT count() FROM mp_analytics.mrt_stock_daily;
SELECT count() FROM mp_analytics.mrt_funnel_daily;
SELECT count() FROM mp_analytics.mrt_ads_daily;

-- System (task execution history)
SELECT count() FROM mp_analytics.sys_task_runs;
SELECT count() FROM mp_analytics.sys_watermarks;
```

### Check Redis Queue Depth
```bash
docker exec bormostats-redis-1 redis-cli -a "$REDIS_PASSWORD" --no-auth-warning LLEN celery
docker exec bormostats-redis-1 redis-cli -a "$REDIS_PASSWORD" --no-auth-warning LLEN wb
docker exec bormostats-redis-1 redis-cli -a "$REDIS_PASSWORD" --no-auth-warning LLEN ozon
```

### Verify Account Configuration
```bash
docker exec -w /app/workers bormostats-worker-1 python3 -c "
from common.accounts import discover_ozon_accounts, discover_wb_accounts
print('WB:', discover_wb_accounts())
print('OZON:', discover_ozon_accounts())
"
```

### Verify Queue Routing (critical)
Check that the worker is listening on ALL queues:
```bash
docker logs bormostats-worker-1 2>&1 | grep "queues"
```
Expected output: `.> etl,wb,ozon,competitor,automation`

If only `etl` is shown, the worker will NOT process WB or Ozon tasks. Fix:
```yaml
# In docker-compose.yml, update worker command:
command: ["celery", "-A", "app.celery_app:celery_app", "worker", "--loglevel=INFO", "--concurrency=4", "-Q", "etl,wb,ozon,competitor,automation"]
```
Then rebuild and restart:
```bash
docker compose build worker
docker compose up -d worker --force-recreate
```

---

## 2. Manual Data Collection

### Problem
The Celery beat runs on schedule (every 15-30 min). When the user needs data NOW, or after fixing a queue routing issue, manual trigger is required.

### Solution: Python send_task() with metrics patch

The celery `call` CLI command fails because the metrics HTTP server port is already bound by the running worker. Instead, use `send_task()` from Python with the metrics startup patched:

```python
#!/usr/bin/env python3
"""manual_collect.py — Trigger full data collection for all accounts."""

import os, sys

# Patch metrics to avoid port conflict
os.environ["CELERY_METRICS_PORT"] = "0"
os.environ["WORKER_METRICS_ENABLED"] = "false"

sys.path.insert(0, "/app/workers")
sys.path.insert(0, "/app")

import app.utils.metrics_export as m
m.start_metrics_http_server = lambda role: None
m.detect_metrics_role = lambda: "caller"

from app.celery_app import celery_app

accounts_wb = ["wb_aimo", "wb_ip"]
accounts_ozon = ["ozon_aimo", "ozon_ip"]

def send(task_name, args):
    celery_app.send_task(task_name, args=args)
    print(f"  OK  {task_name}({args})")

# --- WB incremental tasks ---
for aid in accounts_wb:
    send("tasks.wb_collect.wb_sales_incremental", (aid,))
    send("tasks.wb_collect.wb_orders_incremental", (aid,))
    send("tasks.wb_collect.wb_stocks_snapshot", (aid,))
    send("tasks.wb_collect.wb_funnel_roll", (aid,))

# --- WB backfill (14 days for full picture) ---
for aid in accounts_wb:
    send("tasks.wb_collect.wb_sales_backfill_days", (14, aid))
    send("tasks.wb_collect.wb_orders_backfill_days", (14, aid))
    send("tasks.wb_collect.wb_funnel_backfill_days", (14, aid))

# --- Ozon incremental tasks ---
for aid in accounts_ozon:
    send("tasks.ozon_collect.ozon_postings_incremental", (aid,))
    send("tasks.ozon_collect.ozon_stocks_snapshot", (aid,))
    send("tasks.ozon_collect.ozon_finance_incremental", (aid,))
    send("tasks.ozon_collect.ozon_ads_daily", (aid,))

# --- Ozon backfill ---
for aid in accounts_ozon:
    send("tasks.ozon_collect.ozon_postings_backfill_days", (14, aid))
    send("tasks.ozon_collect.ozon_finance_backfill_days", (30, aid))

# --- Transform & build marts (data → dashboard) ---
send("tasks.transforms.transform_all_recent", ())
send("tasks.marts.build_marts_recent", ())
```

Run from the Hermes container:
```bash
cat manual_collect.py | ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  'docker exec -i -w /app/workers bormostats-worker-1 python3'
```

### Expected Task Count

| Type | Tasks |
|------|-------|
| WB incremental | 8 (4 types × 2 accounts) |
| WB backfill | 6 (3 types × 2 accounts) |
| Ozon incremental | 8 (4 types × 2 accounts) |
| Ozon backfill | 4 (2 types × 2 accounts) |
| Transform + Marts | 2 |
| **Total** | **28** |

### Verify Execution
After 5-10 seconds (tasks complete quickly):
```bash
docker logs bormostats-worker-1 2>&1 | grep -E "received|succeeded|failed" | tail -10
```

---

## 3. Verify Data Flow End-to-End

### Step 1: Raw → ClickHouse arrived?
Check raw tables for row counts > 0.

### Step 2: Run transform + marts manually if marts are empty
```bash
# Same script as above, but only the last two lines:
send("tasks.transforms.transform_all_recent", ())
send("tasks.marts.build_marts_recent", ())
```
Note: if transform already ran (and its internal pipeline rebuild is still locking), marts may be skipped with `reason=lock_not_acquired`. Wait 30s and re-send only the marts task.

### Step 3: Check mart tables for data
```sql
SELECT 
    marketplace, account_id, day, qty, round(revenue, 0) AS rev
FROM mp_analytics.mrt_sales_daily
ORDER BY day DESC, account_id
LIMIT 20
FORMAT PrettyCompact;
```

### Step 4: Summary by account (last N days)
```sql
SELECT 
    CASE 
        WHEN marketplace='ozon' AND account_id='ozon_aimo' THEN 'Озон Аймо'
        WHEN marketplace='ozon' AND account_id='ozon_ip' THEN 'Озон ИП'
        WHEN marketplace='wb' AND account_id='wb_aimo' THEN 'WB Аймо'
        WHEN marketplace='wb' AND account_id='wb_ip' THEN 'WB ИП'
    END AS shop,
    sum(qty) AS qty,
    round(sum(revenue), 0) AS revenue_rub
FROM mp_analytics.mrt_sales_daily
WHERE day >= '2026-07-01'
GROUP BY marketplace, account_id
ORDER BY marketplace, account_id;
```

---

## 4. Common Diagnostics

### All data is 0 — worker processing transform only, not API tasks
**Symptom**: Worker logs show only transform tasks, no WB/Ozon tasks. Redis queue for `celery` is 0.

**Root Cause**: Worker NOT listening on `wb`/`ozon` queues. Tasks were routed there by `TASK_ROUTES` but never consumed.

**Fix**: Add `-Q etl,wb,ozon,competitor,automation` to worker command, rebuild, restart. Then re-send all tasks.

### Ozon Ads returns "missing Ozon credentials"
**Symptom**: `ozon_ads_daily` task completes in <1ms with `reason=capability_unavailable` or `missing Ozon credentials`.

**Root Cause**: Ozon Performance API endpoint `POST /v1/advertising/statistics` returns 404. Either:
  - Account doesn't have advertising enabled (most common)
  - `perf_api_key` is not set or differs from `api_key`
  - The ads endpoint path is wrong for this account's region/plan

**Diagnosis:**
```python
from common.api_clients import get_ozon_client, get_ozon_perf_api_key
client = get_ozon_client("ozon_aimo")
# Try manually:
client.http.post("/v1/advertising/statistics", headers=client._perf_headers(), json={...})
```

**Fix**: User must enable Performance API in Ozon Seller cabinet (Настройки → API → Performance API) and generate separate `client_id` + `api_key` for ads. Add to `.env` as `OZON_ACCOUNT_1_PERF_API_KEY`.

### WB Ads data is missing entirely
**Symptom**: No ads collection for WB at all.

**Root Cause**: The BormoStats codebase has NO WB ads collection task. Registered tasks include `tasks.wb_collect.*` (sales, orders, stocks, funnel) but nothing for advertising/reklama.

**Fix**: Needs custom implementation or WB ads endpoint integration.

### Ozon Finance data doesn't include advertising
The `raw_ozon_finance_ops` table has 5 operation types: `orders`, `services`, `returns`, `other`, `compensation`. None is `advertising`. Ozon advertising costs come through a separate API endpoint (`/v1/advertising/statistics`) which is what `ozon_ads_daily` tries to call.

### Finance data reveals cost structure without separate ads
```sql
SELECT type, count(), round(sum(amount), 0) AS total
FROM mp_analytics.raw_ozon_finance_ops
GROUP BY type
ORDER BY sum(amount) DESC;
```
This gives a partial picture: `services` = -342 595 ₽ (commissions, logistics, etc.) but no ad cost breakdown.

### Rate limiting (429 Too Many Requests)
WB API rate-limits aggressively. Worker logs show:
```
status_code=429 ... reason=throttled
```
This is normal — the worker auto-retries after a delay (`delay_s=58.0`). Tasks will eventually succeed. Not a cause for alarm unless it persists for >5 minutes.

---

## 5. Schedule Reference

| Data | Task | Schedule |
|------|------|----------|
| WB sales | `wb_sales_incremental` | `*/15` every 15 min |
| WB orders | `wb_orders_incremental` | `*/15` |
| WB stocks | `wb_stocks_snapshot` | `*/30` |
| WB funnel | `wb_funnel_roll` | `5` every hour |
| Ozon postings | `ozon_postings_incremental` | `*/20` |
| Ozon stocks | `ozon_stocks_snapshot` | `*/30` |
| Ozon finance | `ozon_finance_incremental` | `50` every 6 hours |
| Ozon ads | `ozon_ads_daily` | `50` every 6 hours |
| Transform | `transform_all_recent` | `5,35` every 30 min |
| Build marts | `build_marts_recent` | `20,50` every 30 min |
| Automation rules | `run_automation_rules` | `0 9,15,21` |
| Prune raw data | `prune_old_raw` | `0 2` daily |
| Data quality | `run_data_quality_checks` | `58` every hour |

Backfill tasks (sales, orders, funnel) run daily at 03:00-03:30 for 14 days.

---

## 6. Quick Reference — SQL for Sales Overview

```sql
-- Today's sales by shop
SELECT day, marketplace, account_id, sum(qty) AS qty, round(sum(revenue),0) AS rev
FROM mp_analytics.mrt_sales_daily
WHERE day = today()
GROUP BY day, marketplace, account_id
ORDER BY marketplace, account_id;

-- Last 7 days trend
SELECT day, round(sum(revenue),0) AS revenue
FROM mp_analytics.mrt_sales_daily
WHERE day >= today() - 7
GROUP BY day
ORDER BY day;

-- Per-product detail (from raw)
SELECT payload:product_name, sum(payload:quantity) AS qty, round(sum(payload:price),0) AS total
FROM mp_analytics.raw_wb_sales
WHERE account_id = 'wb_aimo' AND day >= today() - 7
GROUP BY payload:product_name
ORDER BY total DESC
LIMIT 10;
```
