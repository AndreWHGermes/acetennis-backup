import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

child.sendline("sed -n '94,104p' /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    print(l)

child.sendline('wc -l /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    if l.strip() and 'wc' not in l:
        print('TOTAL:', l)

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
