import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Read lines 96-105
child.sendline("sed -n '96,105p' /etc/caddy/Caddyfile | cat -A")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    if l.strip():
        print(l)

# Count total lines
child.sendline("wc -l /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
print('Total:', child.before.decode().split('\r\n')[-2])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
