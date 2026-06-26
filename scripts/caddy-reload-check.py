import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Check Caddy reload status 
child.sendline('systemctl status caddy.service | grep "Active:"')
child.expect('[#$] ', timeout=5)
print(child.before.decode())

# Check port 80 listeners
child.sendline("ss -tlnp | grep ':80 '")
child.expect('[#$] ', timeout=5)
print('PORT 80:', child.before.decode().split('\r\n')[-2] if '\r\n' in child.before.decode() else child.before.decode())

# Try to curl from host directly to container
child.sendline('curl -s http://172.17.0.3:8097/ | wc -c')
child.expect('[#$] ', timeout=5)
d = child.before.decode().split('\r\n')
print('Direct bytes:', [x for x in d if x.strip() and 'curl' not in x][-1] if any(x.strip() for x in d) else '?')

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
