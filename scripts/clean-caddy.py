import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Remove all marketplace blocks
child.sendline("sed -i '/marketplace.91/,/^}/d' /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
print('Removed old blocks')

# Add one clean block
child.sendline("cat >> /etc/caddy/Caddyfile << 'EOF'")
child.expect('> ', timeout=3)
child.sendline('')
child.expect('> ', timeout=3)
child.sendline('marketplace.91.132.57.16.nip.io {')
child.expect('> ', timeout=3)
child.sendline('    reverse_proxy 172.17.0.3:8097')
child.expect('> ', timeout=3)
child.sendline('}')
child.expect('> ', timeout=3)
child.sendline('EOF')
child.expect('[#$] ', timeout=5)
print('Added clean block')

# Validate
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1; echo VALID_DONE:$?')
child.expect('[#$] ', timeout=10)
res = child.before.decode()
if 'VALID_DONE:0' in res or 'valid' in res.lower():
    print('VALIDATION OK')
    child.sendline('systemctl reload caddy 2>&1; echo RELOAD_DONE:$?')
    child.expect('[#$] ', timeout=5)
    rel = child.before.decode()
    print('RELOAD:', rel.split('RELOAD_DONE')[-2][-100:] if 'RELOAD_DONE' in rel else rel[-100:])
else:
    print('VALIDATION FAILED:', res[-200:])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
