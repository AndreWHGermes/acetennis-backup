import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline('ps aux | grep caddy | grep -v grep')
child.expect('[#$] ', timeout=5)
print('CADDY PROCS:')
print(child.before.decode())

child.sendline('systemctl status caddy 2>&1 | head -10')
child.expect('[#$] ', timeout=5)
print('SYSTEMCTL:')
print(child.before.decode())

child.sendline('cat /etc/caddy/Caddyfile | grep marketplace')
child.expect('[#$] ', timeout=5)
print('VERIFY:')
print(child.before.decode())

child.sendline('systemctl reload caddy 2>&1')
child.expect('[#$] ', timeout=5)
print('RELOAD:')
print(child.before.decode())

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
