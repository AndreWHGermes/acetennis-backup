import pexpect
child = pexpect.spawn('ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1', timeout=15)
child.expect('[#$] ', timeout=15)

# Write a Python script on the host that creates the Caddyfile
child.sendline("cat > /tmp/make_caddy.py << 'MAKEPY'")
child.expect('> ', timeout=3)
child.sendline("content = open('/etc/caddy/Caddyfile','r').read()")
child.expect('> ', timeout=3)
child.sendline("content += chr(10) + chr(10)")
child.expect('> ', timeout=3)
child.sendline("content += '# Marketplace Analytics Dashboard\\n'")
child.expect('> ', timeout=3)
child.sendline("content += 'marketplace.91.132.57.16.nip.io {\\n'")
child.expect('> ', timeout=3)
child.sendline("content += '    reverse_proxy 172.17.0.3:8097\\n'")
child.expect('> ', timeout=3)
child.sendline("content += '}' + chr(10)")
child.expect('> ', timeout=3)
child.sendline("open('/etc/caddy/Caddyfile','w').write(content)")
child.expect('> ', timeout=3)
child.sendline('MAKEPY')
child.expect('[#$] ', timeout=5)
print('SCRIPT WRITTEN')

child.sendline('python3 /tmp/make_caddy.py 2>&1')
child.expect('[#$] ', timeout=5)
print('PYTHON EXECUTED')

child.sendline("wc -l /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=5)
for l in child.before.decode().split('\\r\\n'):
    if l.strip() and 'wc' not in l:
        print('LINES:', l.strip())

child.sendline('tail -4 /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)
out = child.before.decode()
for l in out.split('\\r\\n'):
    print(l)

child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'Error' in out:
    print('FAIL:', out[-300:])
else:
    print('VALID OK')
    child.sendline('systemctl restart caddy 2>&1')
    child.expect('[#$] ', timeout=15)
    child.sendline('sleep 2 && systemctl is-active caddy')
    child.expect('[#$] ', timeout=5)
    for l in child.before.decode().split('\\r\\n'):
        if l.strip() and 'sleep' not in l and 'systemctl' not in l:
            print('ACTIVE:', l.strip())
    child.sendline('curl -s -o /dev/null -w "%{http_code} %{size_download}B" http://marketplace.91.132.57.16.nip.io/')
    child.expect('[#$] ', timeout=10)
    for l in child.before.decode().split('\\r\\n'):
        if l.strip() and 'curl' not in l:
            print('HTTP:', l.strip())

child.sendline('rm /tmp/make_caddy.py')
child.expect('[#$] ', timeout=3)
child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
