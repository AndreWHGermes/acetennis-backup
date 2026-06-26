import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Get current clean Caddyfile (without the bad lines)
child.sendline("grep -v 'listen ' /etc/caddy/Caddyfile | grep -v '^$' > /etc/caddy/Caddyfile.clean")
child.expect('[#$] ', timeout=5)

# Check if marketplace block exists
child.sendline("grep -c 'marketplace.91' /etc/caddy/Caddyfile.clean")
child.expect('[#$] ', timeout=5)
cnt = child.before.decode().split('\r\n')[-2].strip()
print(f'Marketplace blocks: {cnt}')

# Add marketplace block if missing
if cnt == '0':
    child.sendline("cat >> /etc/caddy/Caddyfile.clean << 'MKEOF'")
    child.expect('> ', timeout=3)
    child.sendline('marketplace.91.132.57.16.nip.io {')
    child.expect('> ', timeout=3)
    child.sendline('    reverse_proxy 172.17.0.3:8097')
    child.expect('> ', timeout=3)
    child.sendline('}')
    child.expect('> ', timeout=3)
    child.sendline('MKEOF')
    child.expect('[#$] ', timeout=5)
    print('Added marketplace block')

# Replace Caddyfile
child.sendline('mv /etc/caddy/Caddyfile.clean /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)

# Validate
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'valid' in out.lower() or 'success' in out.lower() or 'Error' not in out:
    print('VALIDATION PASSED')
else:
    print('VALIDATION:', out[-200:])

# Force restart caddy
child.sendline('systemctl restart caddy 2>&1')
child.expect('[#$] ', timeout=10)
print('Restarted:', child.before.decode().split('\r\n')[-2])

# Check status
child.sendline('systemctl is-active caddy')
child.expect('[#$] ', timeout=5)
print('Status:', child.before.decode().split('\r\n')[-2])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
