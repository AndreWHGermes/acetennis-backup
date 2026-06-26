import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Check Caddy's actual running config via admin API
child.sendline('curl -s http://127.0.0.1:2019/config/ | python3 -c "import sys,json; d=json.load(sys.stdin); [print(a.get(\"match\",[{}])[0].get(\"host\",[])) for a in d.get(\"apps\",{}).get(\"http\",{}).get(\"servers\",{}).get(\"srv0\",{}).get(\"routes\",[])]" 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
print('HOSTS in Caddy:')
for l in out.split('\r\n'):
    if l.strip() and 'python3' not in l and 'curl' not in l:
        print(f'  {l}')

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
