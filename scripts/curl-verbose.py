import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Test connection to container
child.sendline('curl -v http://172.17.0.3:8097/ 2>&1 | head -20')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
for l in out.split('\r\n'):
    print(l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
