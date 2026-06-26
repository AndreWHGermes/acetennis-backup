import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Use a simple approach - write command to file on host and execute
child.sendline("cat /etc/caddy/Caddyfile | grep -A 5 'marketplace'")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
print('CADDY BLOCK:')
for line in out.split('\r\n'):
    print(line)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
