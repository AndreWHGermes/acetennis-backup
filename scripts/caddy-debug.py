import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline('cat /etc/caddy/Caddyfile | grep -A 3 marketplace')
child.expect('[#$] ', timeout=5)
print('BLOCK:')
for l in child.before.decode().split('\r\n'):
    print(l)

child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
print('VALIDATE:')
for l in child.before.decode().split('\r\n'):
    print(l)

child.sendline('ss -tlnp | grep caddy')
child.expect('[#$] ', timeout=5)
print('PORTS:')
for l in child.before.decode().split('\r\n'):
    print(l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
