import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# First check the actual Caddyfile for "listen"
child.sendline("grep -n 'listen' /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
print('LISTEN lines:')
for l in child.before.decode().split('\r\n'):
    if l.strip():
        print(l)

# Get full Caddyfile
child.sendline("cat -n /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
# Count lines
lines = [l for l in out.split('\r\n') if l.strip() and l[0].isdigit()]
print(f'Total lines: {len(lines)}')

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
