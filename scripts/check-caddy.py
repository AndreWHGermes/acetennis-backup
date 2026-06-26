import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline('grep -n marketplace.91.132 /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=5)
print('GREP RESULT:')
print(child.before.decode())

child.sendline('cat -n /etc/caddy/Caddyfile | tail -20')
child.expect('[#$] ', timeout=5)
print('LAST 20 LINES:')
print(child.before.decode())

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
