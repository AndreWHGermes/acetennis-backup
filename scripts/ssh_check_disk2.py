#!/opt/hermes/.venv/bin/python
import pexpect
import sys

host = "91.132.57.16"
password = "@ceTenn1s"

cmds = [
    "docker images",
    "docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Size}}\t{{.Status}}'",
    "docker system df -v",
    "df -h /",
]

full_cmd = "echo '---IMAGES---' && " + cmds[0] + \
           " && echo '---CONTAINERS---' && " + cmds[1] + \
           " && echo '---DISK---' && " + cmds[3]

child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no root@{host} {full_cmd}', timeout=120)
child.expect('[Pp]assword:', timeout=15)
child.sendline(password)
child.expect(pexpect.EOF, timeout=120)
output = child.before.decode('utf-8', errors='replace')
print(output)
print(f"\nEXIT_CODE: {child.exitstatus}")
sys.exit(child.exitstatus or 0)
