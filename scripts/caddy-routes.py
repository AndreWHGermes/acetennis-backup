import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1',
    timeout=15
)
child.expect('[#$] ', timeout=15)

# Get Caddy's actual loaded config  
child.sendline("curl -s http://127.0.0.1:2019/config/ | python3 -c 'import sys,json; d=json.load(sys.stdin); print(json.dumps(list(d.get(\"apps\",{}).get(\"http\",{}).get(\"servers\",{}).get(\"srv0\",{}).get(\"routes\",[])),indent=2)[:3000])' 2>&1")
child.expect('[#$] ', timeout=15)
out = child.before.decode()
print('CADDY ROUTES:')
print(out[-2000:])

child.sendline('exit')
child.expect(pexpect.EOF, timeout=3)
