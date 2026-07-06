# Remote Docker Host Deployment — BormoStats

## SSH Access

```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1
# In SSH config: Host acetennis-host (HostName 172.17.0.1, User root)
```

## Syncing Code Changes to BormoStats

The BormoStats project lives on the Docker host at `/opt/bormostats/`.  
Local edits in `/opt/data/bormostats/` are NOT automatically synced.

### 1. Sync files

```bash
cat /opt/data/bormostats/path/to/file.py | \
  ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "cat > /opt/bormostats/path/to/file.py"
```

Key files to sync when changing collectors/tasks:
- `collectors/wb/endpoints.py` — API endpoints
- `collectors/wb/client.py` — client methods  
- `collectors/wb/parsers.py` — response parsers
- `workers/app/tasks/wb_collect.py` — celery tasks
- `workers/app/tasks/transforms.py` — ETL transforms
- `workers/app/beat_schedule.py` — cron schedules
- `workers/app/sql/transforms/*.sql` — transform SQL

### 2. Rebuild Docker images

```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "cd /opt/bormostats/infra/docker && docker compose build worker backend"
```

### 3. Recreate containers

```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "cd /opt/bormostats/infra/docker && docker compose up -d worker beat"
```

If .env changed (e.g., new tokens), Redis also needs recreating:

```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "cd /opt/bormostats/infra/docker && docker compose up -d"
```

### 4. Verify new code

```bash
# Check endpoints in container
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec bormostats-worker-1 grep -n 'advert\|funnel.v3\|stocks-report' /app/collectors/wb/endpoints.py"

# Check tasks  
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec bormostats-worker-1 grep -n 'funnel_daily\|wb_ads' /app/workers/app/tasks/wb_collect.py"
```

## Applying ClickHouse DDL Migrations

Migrations live at `/opt/bormostats/warehouse/migrations/*.sql` on the Docker host.

```bash
# Sync migration file
cat /opt/data/bormostats/warehouse/migrations/0021_wb_ads.sql | \
  ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "cat > /opt/bormostats/warehouse/migrations/0021_wb_ads.sql"

# Apply (pipe to clickhouse-client, use --database flag!)
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i bormostats-clickhouse-1 clickhouse-client -n --database=mp_analytics" \
  < /opt/data/bormostats/warehouse/migrations/0021_wb_ads.sql

# Verify
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec bormostats-clickhouse-1 clickhouse-client \
  -q 'SHOW CREATE TABLE mp_analytics.raw_wb_ads_daily'"
```

**⚠️ Pitfall:** If you forget `--database=mp_analytics`, the table is created in the `default` database. Drop and recreate:
```bash
ssh ... "docker exec ... clickhouse-client -q \"DROP TABLE default.raw_wb_ads_daily\""
ssh ... "docker exec ... clickhouse-client -n --database=mp_analytics" < migration.sql
```

## Testing WB API from Worker Container

```python
# Quick test inside container
from datetime import date
import sys
sys.path.insert(0, '/app')
sys.path.insert(0, '/app/workers')
from collectors.wb.client import WbApiClient
import os

token = os.environ.get('WB_ACCOUNT_2_TOKEN', '')
with WbApiClient(token) as wb:
    # Stocks
    stocks = wb.stocks()
    # Funnel — use date() NOT datetime()
    funnel = wb.funnel_daily(nm_ids, date(2026,7,1), date(2026,7,5))
    # Ads
    campaigns = wb.advert_list()
    stats = wb.advert_stats([campaign_id], date(2026,7,1), date(2026,7,5))
```

Run via SSH:
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec bormostats-worker-1 python3 -c '...'"
```

## Updating WB/Ozon Tokens on Docker Host

Always use vault → write_env, never write tokens directly.

```python
import json, urllib.request
VAULT_URL = "http://127.0.0.1:8766"

# 1. Read token from vault
req = urllib.request.Request(f"{VAULT_URL}/query", data=json.dumps({"name": "wb_account_2"}).encode())
resp = urllib.request.urlopen(req)
token = json.loads(resp.read())["value"]

# 2. Update docker host .env via SSH
import subprocess
cmd = f"sed -i 's|^WB_ACCOUNT_2_TOKEN=.*|WB_ACCOUNT_2_TOKEN={token}|' /opt/bormostats/.env"
subprocess.run(["ssh", "-i", "/opt/data/home/.ssh/id_ed25519", "root@172.17.0.1", cmd])

# 3. Restart containers
subprocess.run(["ssh", "-i", "/opt/data/home/.ssh/id_ed25519", "root@172.17.0.1",
    "cd /opt/bormostats/infra/docker && docker compose up -d worker beat"])
```

**⚠️ Pitfall:** `sed` with special chars in JWT tokens may fail. The JWT token (eyJ...) contains `.` and `-` which are treated as regex metacharacters by `sed`. Always use `|` as delimiter: `s|^VAR=.*|VAR=VALUE|`. Test before full deploy.
