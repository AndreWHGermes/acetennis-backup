import pexpect
import sys

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# First, restore the original Caddyfile - read what we have
child.sendline("wc -l /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
print('Lines:', child.before.decode().split('\r\n')[-2])

# Remove any "listen" lines
child.sendline("sed -i '/^listen /d' /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)

# Check the file structure - look for the problem area
child.sendline(r"cat -n /etc/caddy/Caddyfile | tail -20")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    print(l)

# Try validate
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'Error' in out:
    print('VALIDATION FAILED:', out[-300:])
else:
    print('VALIDATION OK')

    # Try restart
    child.sendline('systemctl restart caddy 2>&1')
    child.expect('[#$] ', timeout=10)
    
    # Check status
    child.sendline('sleep 1 && systemctl is-active caddy')
    child.expect('[#$] ', timeout=5)
    print('Status:', child.before.decode().split('\r\n')[-2])
    
    # Test the endpoint
    child.sendline('curl -s -o /dev/null -w "%{http_code}" http://marketplace.91.132.57.16.nip.io/')
    child.expect('[#$] ', timeout=10)
    out = child.before.decode()
    print('HTTP:', out.split('\r\n')[-2])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
