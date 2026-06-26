# BormoStats Deployment Guide

## Full Deployment Script

```python
import pexpect, secrets, base64

def deploy_bormostats(host_key_path="/opt/data/home/.ssh/id_ed25519", host="172.17.0.1"):
    """Deploy BormoStats on host via SSH"""
    
    # Generate secure passwords
    admin_key = secrets.token_hex(32)
    ch_pw = secrets.token_hex(16)
    redis_pw = secrets.token_hex(16)
    boot_pw = secrets.token_hex(12)
    
    env_content = f"""STACK_NAME=bormostats
APP_ENV=dev
LOG_LEVEL=INFO
TZ=Europe/Moscow
CLICKHOUSE_MEMORY_LIMIT=1g
CLICKHOUSE_MEMORY_RESERVATION=256m
CLICKHOUSE_CPU_LIMIT=1.0
CH_HOST=clickhouse
CH_PORT=8123
CH_HTTP_HOST_PORT=18123
BOOTSTRAP_CH_ADMIN_USER=bootstrap_admin
BOOTSTRAP_CH_ADMIN_PASSWORD={boot_...n CH_USER=analytics_app
CH_PASSWORD={ch_...n CH_DB=mp_analytics
BACKEND_HOST_PORT=18080
BACKEND_TLS_HOST_PORT=18443
METABASE_HOST_PORT=13000
TLS_SERVER_NAME=localhost
TLS_CERT_DAYS=30
WB_STATISTICS_API_KEY=
OZON_CLIENT_ID=
OZON_API_KEY=
ADMIN_API_KEY={admin_key}
"""
    
    encoded = base64.b64encode(env_content.encode()).decode()
    
    child = pexpect.spawn(
        f'ssh -o StrictHostKeyChecking=no -i {host_key_path} root@{host}',
        timeout=300
    )
    child.expect('[#$] ', timeout=15)
    
    # Clone if not exists
    child.sendline('ls /opt/bormostats/.git 2>/dev/null || git clone https://github.com/Bormotoon/BormoStats.git /opt/bormostats')
    child.expect('[#$] ', timeout=30)
    
    # Write .env via base64
    child.sendline(f'echo {encoded} | base64 -d > /opt/bormostats/.env')
    child.expect('[#$] ', timeout=5)
    
    # Generate TLS certs
    child.sendline('mkdir -p /opt/bormostats/infra/nginx/certs && [ -s /opt/bormostats/infra/nginx/certs/tls.crt ] || openssl req -x509 -nodes -newkey rsa:2048 -days 365 -keyout /opt/bormostats/infra/nginx/certs/tls.key -out /opt/bormostats/infra/nginx/certs/tls.crt -subj "/CN=localhost" 2>/dev/null')
    child.expect('[#$] ', timeout=10)
    
    # Clean old containers
    child.sendline('cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml down -v 2>&1 | tail -1')
    child.expect('[#$] ', timeout=30)
    
    # Start
    child.sendline('cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml up -d --build 2>&1')
    child.expect('[#$] ', timeout=300)
    
    # Log what was deployed
    child.sendline('docker ps --format "table {{.Names}}\t{{.Status}}" 2>&1 | grep bormostats')
    child.expect('[#$] ', timeout=10)
    result = child.before.decode()
    
    child.sendline('exit')
    child.expect(pexpect.EOF, timeout=3)
    return result
```

## Environment Variables That MUST Be Real (No Placeholders)

BormoStats backend validates all env vars at startup. InvalidConfigurationError is raised for:

| Variable | Requirement | Example |
|----------|-------------|---------|
| `CH_USER` | Must NOT be 'default' or 'admin' | `analytics_app` |
| `CH_PASSWORD` | Must be set to strong value | `openssl rand -hex 16` |
| `ADMIN_API_KEY` | Must be set to strong value | `openssl rand -hex 32` |
| `WB_STATISTICS_API_KEY` | Real WB API token | From WB personal account |
| `OZON_CLIENT_ID` | Real Ozon Client ID | From Ozon settings |
| `OZON_API_KEY` | Real Ozon API key | From Ozon settings |

## Minimal Memory Configuration (2-3GB available)

```
CLICKHOUSE_MEMORY_LIMIT=1g       # Default is 2g
CLICKHOUSE_MEMORY_RESERVATION=256m
REDIS_MEMORY_LIMIT=256m
BACKEND_MEMORY_LIMIT=256m
WORKER_MEMORY_LIMIT=512m
BEAT_MEMORY_LIMIT=128m
METABASE_MEMORY_LIMIT=          # Skip Metabase to save memory
METABASE_MEMORY_RESERVATION=
```

## UI Access

After deployment:
- **Backend API:** http://host:18080/health
- **Web UI:** https://host:18443/ui/ (TLS self-signed)
- **Metabase:** http://host:13000/ (if enabled)

## Troubleshooting

- `proxy (nginx) Created but not Running` → TLS certs missing. Generate with openssl.
- `backend unhealthy` → .env has placeholder values. Check CH_USER, CH_PASSWORD, ADMIN_API_KEY.
- `worker/beat restarting` → Missing WB/Ozon API keys. Harmless but noisy.
- `Port conflicts` → Stop old containers first: `docker compose down -v`
- `ClickHouse OOM` → Reduce CLICKHOUSE_MEMORY_LIMIT to 512m for very low-RAM servers.
