#!/usr/bin/env python3
"""Upload PHP script to remote host via SSH and execute in Docker."""
import pexpect
import sys

HOST = "91.132.57.16"
PASSW = "@ceTenn1s"
USER = "root"

with open('/tmp/update_page159.php', 'r') as f:
    php_script = f.read()

# Encode the script as base64
import base64
encoded = base64.b64encode(php_script.encode()).decode()

# Commands to execute:
# 1. Decode base64 and write to file
# 2. Copy to docker
# 3. Execute inside docker
cmds = [
    f"echo '{encoded}' | base64 -d > /root/update_page159.php",
    "wc -c /root/update_page159.php",
    "docker cp /root/update_page159.php wp-demo:/tmp/update_page159.php",
    "docker exec wp-demo php /tmp/update_page159.php"
]

child = pexpect.spawn(
    f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 {USER}@{HOST}",
    encoding='utf-8', timeout=60
)
child.expect('password:', timeout=10)
child.sendline(PASSW)
child.expect('[$#]', timeout=10)

for cmd in cmds:
    print(f">>> {cmd}")
    child.sendline(cmd)
    # For the last command, wait for EOF
    if cmd == cmds[-1]:
        child.expect(pexpect.EOF, timeout=30)
    else:
        child.expect('[$#]', timeout=15)

output = child.before.strip() if child.before else ""
print("Output:")
print(output)

# Verify
if 'gbm-slider-free' in output and 'YES' in output:
    print("\n✓ SUCCESS: Cover block with gbm-slider-free was added!")
elif 'ERROR' in output:
    print(f"\n✗ ERROR detected in output")
else:
    print(f"\nResults above - check manually")
