import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline('systemctl is-active caddy')
child.expect('[#$] ', timeout=5)
out = child.before.decode()
print('Status:', out.split('\r\n')[-2].strip())

if 'active' in out:
    child.sendline("curl -s http://marketplace.91.132.57.16.nip.io/ | wc -c")
    child.expect('[#$] ', timeout=10)
    cb = child.before.decode()
    print('Response:', [l.strip() for l in cb.split('\r\n') if l.strip() and 'wc' not in l and 'curl' not in l])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
