import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline('systemctl status caddy.service --no-pager 2>&1 | tail -20')
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    print(l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
