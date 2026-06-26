import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Check what Caddy returns
child.sendline("curl -sv http://marketplace.91.132.57.16.nip.io/ 2>&1 | head -30")
child.expect('[#$] ', timeout=10)
out = child.before.decode()
print('CURL:')
for l in out.split('\r\n'):
    print(l)

# Check if 8097 is accessible from host
child.sendline("curl -s http://172.17.0.3:8097/ | head -3")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
print('CONT:\n', out.split('\r\n')[-2] if '\r\n' in out else out)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
