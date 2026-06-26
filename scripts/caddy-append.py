import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Create a separate config fragment
child.sendline("cat > /tmp/marketplace.conf << 'MARKEOF'")
child.expect('> ', timeout=3)
child.sendline('')
child.expect('> ', timeout=3)
child.sendline('marketplace.91.132.57.16.nip.io {')
child.expect('> ', timeout=3)
child.sendline('\treverse_proxy 172.17.0.3:8097')
child.expect('> ', timeout=3)
child.sendline('}')
child.expect('> ', timeout=3)
child.sendline('MARKEOF')
child.expect('[#$] ', timeout=5)
print('Created frag')

# Append to Caddyfile
child.sendline('cat /tmp/marketplace.conf >> /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)

# Validate
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
print('VALIDATE:', 'OK' if 'Error' not in out else 'FAIL')
if 'Error' in out:
    print(out[-300:])

# Check if it passes
if 'Error' not in out:
    child.sendline('systemctl restart caddy 2>&1')
    child.expect('[#$] ', timeout=15)
    print('Restart issued')
    
    child.sendline('sleep 2 && systemctl is-active caddy')
    child.expect('[#$] ', timeout=5)
    for l in child.before.decode().split('\r\n'):
        if l.strip() and 'sleep' not in l:
            print('Status:', l.strip())

child.sendline('rm /tmp/marketplace.conf')
child.expect('[#$] ', timeout=3)
child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
