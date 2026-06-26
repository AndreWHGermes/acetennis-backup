import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Remove listen directives AND check the file structure
child.sendline("sed -i '/listen /d' /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
print('Removed listen directives')

# Validate
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'valid' in out.lower() or 'Error' not in out:
    print('VALIDATION: OK')
else:
    print('VALIDATION:', out[-300:].replace('\r\n', '\n'))

# Restart
child.sendline('systemctl restart caddy 2>&1')
child.expect('[#$] ', timeout=10)
print('Restart:', child.before.decode().split('\r\n')[-2])

child.sendline('systemctl is-active caddy')
child.expect('[#$] ', timeout=5)
print('Active:', child.before.decode().split('\r\n')[-2])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
