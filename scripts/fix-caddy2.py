import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Fix the broken sablino block - remove listen directive
child.sendline("sed -i '14d' /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)

# Add marketplace block at the end
child.sendline("cat >> /etc/caddy/Caddyfile << 'EOF'")
child.expect('> ', timeout=3)
child.sendline('')
child.expect('> ', timeout=3)
child.sendline('# Marketplace Analytics Dashboard')
child.expect('> ', timeout=3)
child.sendline('marketplace.91.132.57.16.nip.io {')
child.expect('> ', timeout=3)
child.sendline('    reverse_proxy 172.17.0.3:8097')
child.expect('> ', timeout=3)
child.sendline('}')
child.expect('> ', timeout=3)
child.sendline('EOF')
child.expect('[#$] ', timeout=5)
print('Added marketplace block')

# Validate
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1; echo VALIDATE_DONE')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'VALID' in out.upper() or 'valid' in out.lower():
    print('VALIDATION OK')
else:
    print('VALIDATION:', out[:200])

# Check that line 14 is fixed
child.sendline("cat -n /etc/caddy/Caddyfile | head -18")
child.expect('[#$] ', timeout=5)
for l in child.before.decode().split('\r\n'):
    if 'listen' in l.lower():
        print(f'WARNING: {l}')

# Reload
child.sendline('systemctl reload caddy 2>&1; echo RELOAD_DONE')
child.expect('[#$] ', timeout=5)
print('Reloaded:', child.before.decode().split('RELOAD')[-2].strip()[-100:])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
print('DONE')
