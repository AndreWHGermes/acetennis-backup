import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Read the full Caddyfile to see what's wrong
child.sendline("cat -n /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
print('FULL CADDYFILE:')
for l in out.split('\r\n'):
    print(l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
