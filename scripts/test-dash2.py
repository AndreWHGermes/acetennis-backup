import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline('curl -s http://127.0.0.1:8097/api/health')
child.expect('[#$] ', timeout=10)
res = child.before.decode()
print('HEALTH:', res.split('\r\n')[-2])

child.sendline('curl -s -o /dev/null -w "%{http_code} %{size_download}B" http://marketplace.91.132.57.16.nip.io/')
child.expect('[#$] ', timeout=10)
res = child.before.decode()
print('PUBLIC:', res.split('\r\n')[-2])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
