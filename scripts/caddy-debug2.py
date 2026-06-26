import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Get the actual error
child.sendline('journalctl -xeu caddy.service --no-pager 2>&1 | grep -A 5 "Error:" | tail -10')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
for l in out.split('\r\n'):
    if l.strip():
        print(l)

# Also check the Caddyfile structure around the end
child.sendline("cat -A /etc/caddy/Caddyfile | tail -5")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    print(repr(l))

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
