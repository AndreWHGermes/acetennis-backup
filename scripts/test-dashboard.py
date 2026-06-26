import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Check from host
child.sendline('curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8097/ 2>&1')
child.expect('[#$] ', timeout=5)
print('HOST 127.0.0.1:8097:', child.before.decode().split('\r\n')[-2])

child.sendline('curl -s -o /dev/null -w "%{http_code}" http://marketplace.91.132.57.16.nip.io/ 2>&1')
child.expect('[#$] ', timeout=10)
print('HOST nip.io:', child.before.decode().split('\r\n')[-2])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
