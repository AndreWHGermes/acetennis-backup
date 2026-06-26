import pexpect, secrets

admin_key = secrets.token_hex(32)
ch_pw = secrets.token_hex(16)
redis_pw = secrets.token_hex(16)
boot_pw = secrets.token_hex(12)

env_content = f"""STACK_NAME=bormostats
APP_ENV=dev
LOG_LEVEL=INFO
TZ=Europe/Moscow

CH_HOST=clickhouse
CH_PORT=8123
CH_HTTP_HOST_PORT=18123
BOOTSTRAP_CH_HOST=127.0.0.1
BOOTSTRAP_CH_PORT=18123
BOOTSTRAP_CH_ADMIN_USER=bootstrap_admin
BOOTSTRAP_CH_ADMIN_PASSWORD={boot_pw}
CH_USER=analytics_app
CH_PASSWORD={ch_pw}
CH_DB=mp_analytics
CH_POOL_MAXSIZE=16

REDIS_URL=redis://redis:6379/0
REDIS_PASSWORD={redis_pw}

BACKEND_HOST_PORT=18080
BACKEND_TLS_HOST_PORT=18443
METABASE_HOST_PORT=13000
WORKER_METRICS_HOST_PORT=19101
BEAT_METRICS_HOST_PORT=19102
TLS_SERVER_NAME=localhost
TLS_CERT_DAYS=30

CLICKHOUSE_MEMORY_LIMIT=1g
CLICKHOUSE_MEMORY_RESERVATION=256m
CLICKHOUSE_CPU_LIMIT=1.0
BACKEND_MEMORY_LIMIT=256m
BACKEND_MEMORY_RESERVATION=64m
BACKEND_CPU_LIMIT=0.5
WORKER_MEMORY_LIMIT=512m
WORKER_MEMORY_RESERVATION=128m
WORKER_CPU_LIMIT=0.5
BEAT_MEMORY_LIMIT=128m
BEAT_MEMORY_RESERVATION=32m
BEAT_CPU_LIMIT=0.3
REDIS_MEMORY_LIMIT=256m
REDIS_MEMORY_RESERVATION=64m
REDIS_CPU_LIMIT=0.3

WB_STATISTICS_API_KEY=
WB_API_KEY=
OZON_CLIENT_ID=
OZON_API_KEY=
OZON_POSTINGS_SCHEMAS=fbs,fbo
ADMIN_API_KEY={admin_key}
TG_BOT_TOKEN=
"""

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=30
)
child.expect('[#$] ', timeout=15)

# Write file using base64 to avoid quoting issues
import base64
encoded = base64.b64encode(env_content.encode()).decode()
child.sendline(f'echo {encoded} | base64 -d > /opt/bormostats/.env')
child.expect('[#$] ', timeout=5)
print('ENV written via base64')

# Verify no placeholders
child.sendline('grep -c "*** .env; echo "---"; grep "ADMIN_API_KEY=" /opt/bormostats/.env | head -1')
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    if 'ADMIN_API_KEY' in l:
        print('KEY:', l[:50])

# Clean and restart
child.sendline('cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml down -v 2>&1 | tail -2')
child.expect('[#$] ', timeout=30)

child.sendline('cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml up -d 2>&1')
child.expect('[#$] ', timeout=180)
out = child.before.decode()
for l in out.split('\r\n'):
    if any(w in l.lower() for w in ['started', 'healthy', 'error', 'created']):
        print(l)

child.sendline('cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml ps')
child.expect('[#$] ', timeout=15)
out = child.before.decode()
for l in out.split('\r\n'):
    if l.strip() and 'docker' not in l and 'cd' not in l and 'compose' not in l:
        print(l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
