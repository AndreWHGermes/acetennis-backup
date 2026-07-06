# BormoStats — Infrastructure & Data Fix Runbook

## Docker Host Setup
- **Host:** 172.17.0.1 (Docker host, accessible from Hermes container)
- **SSH:** `ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1`
- **Project dir:** `/opt/bormostats/` on host
- **Local copy:** `/opt/data/bormostats/` in Hermes container
- **Frontend:** React 19 SPA, served via nginx proxy
- **Backend:** FastAPI, port 8000 inside container (`uvicorn app.main:app --host 0.0.0.0 --port 8000`)

## Container Status (7 containers)
| Container | Internal Port | Health |
|-----------|:------------:|:------:|
| bormostats-worker-1 | Celery worker | ✅ healthy |
| bormostats-backend-1 | FastAPI :8000 | ✅ healthy |
| bormostats-beat-1 | Celery beat | ✅ healthy |
| bormostats-redis-1 | Redis | ✅ healthy |
| bormostats-proxy-1 | nginx | ⚠️ unhealthy (non-critical) |
| bormostats-clickhouse-1 | ClickHouse :9000/:8123 | ✅ healthy |
| bormostats-metabase-1 | Metabase | ✅ healthy |

## Key File Paths
- **Frontend sources:** `/opt/bormostats/frontend/src/`
- **Frontend build:** `/opt/bormostats/frontend/dist/`
- **Backend API:** `/opt/bormostats/backend/app/`
- **Worker tasks:** `/opt/bormostats/workers/app/tasks/`
- **Transform SQL:** `/opt/bormostats/workers/app/sql/transforms/`
- **ClickHouse migrations:** `/opt/bormostats/workers/app/sql/migrations/`
- **Parser code:** `/opt/bormostats/collectors/wb/parsers.py`, `/opt/bormostats/collectors/ozon/parsers.py`

## Deploying Frontend Changes
```bash
# Copy files from Hermes container to host
scp -i /opt/data/home/.ssh/id_ed25519 local_file root@172.17.0.1:/opt/bormostats/frontend/src/...

# Build on host
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "cd /opt/bormostats/frontend && npm install && npm run build"
```

## Fixing Parser Inside Container (read-only fs)
Since worker container is `read_only: true`, you cannot edit files in-place:
```bash
# Option 1: docker cp
docker cp fixed_parsers.py bormostats-worker-1:/app/collectors/wb/parsers.py

# Option 2: Rebuild image
cd /opt/bormostats && docker compose build worker && docker compose up -d worker --force-recreate
```

## Sending Celery Tasks Manually
```python
docker exec -w /app/workers bormostats-worker-1 python3 -c "
import os; os.environ['CELERY_METRICS_PORT'] = '0'; os.environ['WORKER_METRICS_ENABLED'] = 'false'
import app.utils.metrics_export as m; m.start_metrics_http_server = lambda role: None; m.detect_metrics_role = lambda: 'caller'
from app.celery_app import celery_app
celery_app.send_task('tasks.transforms.transform_all_recent', args=())
celery_app.send_task('tasks.marts.build_marts_recent', args=())
"
```

## ClickHouse Direct Queries
```bash
docker exec bormostats-clickhouse-1 clickhouse-client -q "SELECT count() FROM mp_analytics.stg_sales"
```
Parameters: `-u analytics_app --password "$(grep CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2)" -d mp_analytics`

## Known WB Parser Issue (FIXED 2026-07-05)
**File:** `/opt/bormostats/collectors/wb/parsers.py` line 61
```python
# OLD (broken): ppvzForPay doesn't exist in API response
"payout_rub": (_safe_float(item.get("ppvzForPay")) or 0.0) / 100.0,

# NEW (fixed): use forPay which IS in the response (already in rubles)
"payout_rub": _safe_float(item.get("forPay")) or 0.0,
```

## Ozon Credentials Location
Ozon keys (`OZON_ACCOUNT_1_CLIENT_ID`, `OZON_ACCOUNT_1_API_KEY`, etc.) live ONLY on the Docker host at `/opt/bormostats/.env`. The local `/opt/data/bormostats/.env` does NOT have them. To read:
```bash
ssh root@172.17.0.1 "grep OZON_ACCOUNT /opt/bormostats/.env"
```
