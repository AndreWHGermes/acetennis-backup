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

## Operational Issues (Discovered in Production)

### ❌ Backend Unhealthy: "Too many open files" → ClickHouse

**Симптом:** Backend контейнер Up 4 days (unhealthy), в логах:
```
HTTPConnection(host='clickhouse', port=8123): Failed to establish a new connection:
[Errno 24] Too many open files
```

**Причина:** Системный лимит open files на хосте (обычно 1024). ClickHouse держит много соединений, и лимит исчерпывается.

**Фикс на хосте:**
```bash
echo "fs.file-max = 500000" >> /etc/sysctl.conf && sysctl -p
# Перезапустить стэк:
cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml down && docker compose -f infra/docker/docker-compose.yml up -d
```

### ❌ Proxy Container Missing (Dependency Cascade)

**Симптом:** Контейнер `bormostats-proxy-1` не создан. Docker ps показывает только backend, worker, beat, metabase, redis, clickhouse.

**Причина:** Nginx proxy объявлен в docker-compose.yml с условием:
```yaml
depends_on:
  backend:
    condition: service_healthy
```
Пока backend unhealthy, proxy **никогда не стартанёт** — даже с TLS-сертификатами. Это каскадная блокировка.

**Порядок фикса:**
1. Починить backend (см. "Too many open files" или .env)
2. Убедиться что TLS сертификаты есть: `ls /opt/bormostats/infra/nginx/certs/tls.crt`
3. Если нет — сгенерировать: `openssl req -x509 -nodes -newkey rsa:2048 -days 365 -keyout /opt/bormostats/infra/nginx/certs/tls.key -out /opt/bormostats/infra/nginx/certs/tls.crt -subj "/CN=localhost"`
4. Перезапустить стэк

### ❌ Frontend Not Built — UI Not Served

**Симптом:** После `docker compose up` нет контейнера, который бы раздавал фронтенд. При обращении на https://host:18443/ui/ — 404 или nginx default page.

**Причина:** React SPA (фронтенд) **не собирается в Docker-образ**. Он живёт в `/opt/bormostats/frontend/` и требует ручной сборки:
```bash
cd /opt/bormostats/frontend
npm install     # ~1 min
npm run build   # → dist/
```
После сборки `dist/` нужно либо отдавать через nginx (прокси), либо через backend как StaticFiles.

**Важно:** В docker-compose.yml нет сервиса для фронтенда! StaticFiles в backend (`app/main.py`) должно монтировать собранный frontend/dist. Проверить:
```python
# search_files: "staticfiles" or "StaticFiles" in backend/app/main.py
```

### ⚠️ All Containers Bind to 127.0.0.1 Only

Все порты BormoStats в docker-compose.yml проброшены на `127.0.0.1:<port>`, то есть доступны **только с хоста**, не из внешней сети:
```yaml
ports:
  - "127.0.0.1:${BACKEND_HOST_PORT:-18080}:8080"
  - "127.0.0.1:${BACKEND_TLS_HOST_PORT:-18443}:8443"
  - "127.0.0.1:${METABASE_HOST_PORT:-13000}:3000"
```

**Чтобы сделать доступным снаружи:** Добавить reverse_proxy в Caddy на хосте, либо убрать `127.0.0.1:` из docker-compose.yml (не рекомендуется без фаервола).

### 🔄 Systemd Services (Legacy) vs Docker Compose

На хосте есть systemd unit-файлы (`/opt/bormostats/infra/systemd/bormostats-*.service`), но они **неактивны**. BormoStats работает исключительно через Docker Compose. Systemd-файлы — это legacy/альтернативный способ развёртывания без Docker. Не пытаться их включать, пока работает Docker Compose.

### 🩺 Health Check Commands (from Hermes container)

```bash
# SSH на хост
ssh -i /opt/data/home/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new root@172.17.0.1

# Все контейнеры bormostats
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep bormostats

# Логи бэкенда
docker logs bormostats-backend-1 --tail 30

# Проверка .env
grep -E "HOST_PORT|METRICS_HOST|API_KEY|PASSWORD" /opt/bormostats/.env

# Занятые порты на хосте (исключая 127.0.0.1)
ss -tlnp | grep -v "127.0.0.1:"
```
