import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline('systemctl status caddy.service 2>&1 | tail -20')
child.expect('[#$] ', timeout=5)
print('STATUS:')
for l in child.before.decode().split('\r\n'):
    print(l)

child.sendline('journalctl -xeu caddy.service 2>&1 | tail -10 | grep -i error')
child.expect('[#$] ', timeout=5)
print('ERRORS:')
for l in child.before.decode().split('\r\n'):
    if l.strip():
        print(l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
