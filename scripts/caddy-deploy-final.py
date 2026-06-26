import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Read the last few lines carefully
child.sendline("cat -n /etc/caddy/Caddyfile | tail -10")
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\r\n'):
    print(repr(l))

# Now add the marketplace block properly with blank lines before it
child.sendline("echo '' >> /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=3)
child.sendline("echo '' >> /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=3)
child.sendline("echo '# Marketplace Analytics Dashboard' >> /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=3)
child.sendline("echo 'marketplace.91.132.57.16.nip.io {' >> /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=3)
child.sendline("echo '    reverse_proxy 172.17.0.3:8097' >> /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=3)
child.sendline("echo '}' >> /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=3)

# Validate
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'Error' in out:
    print('FAIL:', out[-200:])
    sys.exit(1)
else:
    print('VALIDATION OK')

# Restart Caddy
child.sendline('systemctl restart caddy 2>&1')
child.expect('[#$] ', timeout=15)
print('Restart issued')

# Check status
child.sendline('sleep 2 && systemctl is-active caddy')
child.expect('[#$] ', timeout=5)
status = child.before.decode().split('\r\n')[-2].strip()
print('Status:', status)

# Test 
if status == 'active':
    child.sendline("curl -s http://marketplace.91.132.57.16.nip.io/ | wc -c")
    child.expect('[#$] ', timeout=10)
    out = child.before.decode()
    print('Response bytes:', [l for l in out.split('\r\n') if l.strip() and 'wc' not in l][-1] if any(l.strip() for l in out.split('\r\n')) else '?')

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
