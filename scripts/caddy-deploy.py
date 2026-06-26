import pexpect
import sys

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Check if already there
child.sendline('grep -c marketplace.91 /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)
output = child.before.decode().strip()
count = [l for l in output.split('\r\n') if l.strip()][-1]
print('COUNT:', count)

if count == '0':
    lines = [
        '',
        '# Marketplace Analytics Dashboard',
        'marketplace.91.132.57.16.nip.io {',
        '    tls internal',
        '    reverse_proxy 172.17.0.3:8097',
        '}',
    ]
    for line in lines:
        safe = line.replace('"', '\\"')
        child.sendline(f'echo "{safe}" >> /etc/caddy/Caddyfile')
        child.expect('[#$] ', timeout=3)
    
    child.sendline('caddy fmt --overwrite /etc/caddy/Caddyfile 2>&1')
    child.expect('[#$] ', timeout=10)
    print('FMT:', child.before.decode().strip())
    
    child.sendline('caddy reload 2>&1')
    child.expect('[#$] ', timeout=10)
    print('RELOAD:', child.before.decode().strip())
    print('DEPLOYED')
else:
    print('ALREADY_EXISTS')

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
