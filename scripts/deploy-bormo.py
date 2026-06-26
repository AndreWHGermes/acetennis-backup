import pexpect
import secrets

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=300
)
child.expect('[#$] ', timeout=15)

# Write .env via Python on host
child.sendline('python3 -c "')
child.expect('> ', timeout=3)

lines = [
    'import os',
    'env = """',
    'STACK_NAME=bormostats',
    'APP_ENV=dev',
    'LOG_LEVEL=INFO',
    'TZ=Europe/Moscow',
    'CLICKHOUSE_MEMORY_LIMIT=1g',
    'CLICKHOUSE_MEMORY_RESERVATION=256m',
    'CH_DB=mp_analytics',
    'BACKEND_HOST_PORT=18080',
    'BACKEND_TLS_HOST_PORT=18443',
    'TLS_SERVER_NAME=localhost',
    'TLS_CERT_DAYS=30',
    'WB_STATISTICS_API_KEY=',
    'OZON_CLIENT_ID=',
    'OZON_API_KEY=',
    '"""',
    'open("/opt/bormostats/.env","w").write(env)',
]
for line in lines:
    child.sendline(line)
    child.expect('> ', timeout=2)

child.sendline('"')
child.expect('[#$] ', timeout=5)
print('ENV written')

# Start docker compose
child.sendline('cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml up -d --build 2>&1')
# Wait for build and start - this takes time
child.expect('[#$] ', timeout=600)
out = child.before.decode()
for l in out.split('\r\n'):
    if any(w in l.lower() for w in ['done', 'error', 'running', 'started', 'container']):
        print(l)

# Check status
child.sendline('docker compose -f infra/docker/docker-compose.yml ps')
child.expect('[#$] ', timeout=15)
out = child.before.decode()
for l in out.split('\r\n'):
    if l.strip():
        print(l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
