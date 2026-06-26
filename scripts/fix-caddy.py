import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Replace TLS block with plain HTTP block
child.sendline("sed -i 's/tls internal/listen 127.0.0.1:8097/' /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
print('SED done')

# Or better - remove the old block and add a simple http version
child.sendline("cat /etc/caddy/Caddyfile | grep -v 'marketplace.91.132.57.16' | grep -v 'tls internal' | grep -v 'reverse_proxy 172.17' > /etc/caddy/Caddyfile.new")
child.expect('[#$] ', timeout=5)

# Add proper block without TLS
child.sendline("cat >> /etc/caddy/Caddyfile.new << 'EOF'")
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

child.sendline('mv /etc/caddy/Caddyfile.new /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)

child.sendline('caddy fmt --overwrite /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)

child.sendline('systemctl reload caddy 2>&1')
child.expect('[#$] ', timeout=5)
print('RELOADED')

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
print('DONE')
