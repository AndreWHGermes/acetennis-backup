import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline("cat -n /etc/caddy/Caddyfile | head -18")
child.expect('[#$] ', timeout=5)
print('HEAD:')
for l in child.before.decode().split('\r\n'):
    print(l)

child.sendline("cat -n /etc/caddy/Caddyfile | grep marketplace")
child.expect('[#$] ', timeout=5)
print('MARKET:')
for l in child.before.decode().split('\r\n'):
    print(l)

child.sendline("cat -n /etc/caddy/Caddyfile | grep -c 'reverse_proxy 172.17.0.3:8097'")
child.expect('[#$] ', timeout=5)
print('COUNT proxy lines:', child.before.decode().split('\r\n')[-2] if '\r\n' in child.before.decode() else child.before.decode())

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
