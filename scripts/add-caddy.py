import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Add block
child.sendline('cat >> /etc/caddy/Caddyfile << CADDYEOF')
child.expect('> ', timeout=3)
child.sendline('')
child.expect('> ', timeout=3)
child.sendline('# Marketplace Analytics Dashboard')
child.expect('> ', timeout=3)
child.sendline('marketplace.91.132.57.16.nip.io {')
child.expect('> ', timeout=3)
child.sendline('    tls internal')
child.expect('> ', timeout=3)
child.sendline('    reverse_proxy 172.17.0.3:8097')
child.expect('> ', timeout=3)
child.sendline('}')
child.expect('> ', timeout=3)
child.sendline('CADDYEOF')
child.expect('[#$] ', timeout=5)
print('ADDED')

child.sendline('caddy fmt --overwrite /etc/caddy/Caddyfile 2>&1; echo FMT_DONE')
child.expect('[#$] ', timeout=10)
print('FMT:', child.before.decode())

child.sendline('caddy reload 2>&1; echo RELOAD_DONE')
child.expect('[#$] ', timeout=10)
print('RELOAD:', child.before.decode())

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
print('DONE')
