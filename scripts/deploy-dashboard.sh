#!/opt/hermes/.venv/bin/python3
"""SSH to host and add Caddy block"""
import pexpect, sys

HOST = "172.17.0.1"
KEY = "/opt/data/home/.ssh/id_ed25519"

block = """
# Marketplace Analytics Dashboard
marketplace.91.132.57.16.nip.io {
    tls internal
    reverse_proxy 172.17.0.3:8097
}
"""

# First check if already exists
child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no -i {KEY} root@{HOST}', timeout=15)
child.expect('[#$] ', timeout=15)
child.sendline('grep -q marketplace.91 /etc/caddy/Caddyfile && echo EXISTS || echo MISSING')
child.expect('[#$] ', timeout=5)
res = child.before.decode()
print(f"Check result: {res.strip()}")

if 'EXISTS' in res:
    print("✅ Already in Caddyfile")
    child.sendline('exit')
    child.expect(pexpect.EOF, timeout=5)
    sys.exit(0)

# Add block using printf
escaped = block.replace('"', '\\"').replace('\n', '\\n').replace('{', '\\{').replace('}', '\\}')
child.sendline(f'printf "{escaped}" >> /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)
print(f"Appended: {child.before.decode()}")

child.sendline('caddy fmt --overwrite /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
fmt_res = child.before.decode()
print(f"fmt: {fmt_res.strip()}")

child.sendline('caddy reload 2>&1')
child.expect('[#$] ', timeout=10)
reload_res = child.before.decode()
print(f"reload: {reload_res.strip()}")

child.sendline('exit')
child.expect(pexpect.EOF, timeout=5)
print("✅ Deployed!")
