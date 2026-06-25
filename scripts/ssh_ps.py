#!/opt/hermes/.venv/bin/python
import pexpect
import sys

host = "91.132.57.16"
password = "@ceTenn1s"
cmd = """docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Size}}\t{{.Status}}' 2>&1"""

child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no root@{host} "{cmd}" 2>&1', timeout=60)
child.expect('[Pp]assword:', timeout=15)
child.sendline(password)
child.expect(pexpect.EOF, timeout=120)
output = child.before.decode('utf-8', errors='replace')
print(output)
sys.exit(0)
