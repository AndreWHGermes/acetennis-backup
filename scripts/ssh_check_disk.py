#!/opt/hermes/.venv/bin/python
import pexpect
import sys

host = "91.132.57.16"
password = "@ceTenn1s"

cmds = [
    "docker system df",
    "docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}' | sort",
    "docker ps -a --format '{{.Names}}\t{{.Status}}\t{{.Size}}'",
    "docker volume ls",
    "df -h /",
    "du -sh /var/lib/docker/*/ 2>/dev/null | sort -rh | head -10",
]

full_cmd = "echo '---DOCKER_SYSTEM_DF---' && " + cmds[0] + \
           " && echo '---IMAGES---' && " + cmds[1] + \
           " && echo '---CONTAINERS---' && " + cmds[2] + \
           " && echo '---VOLUMES---' && " + cmds[3] + \
           " && echo '---DISK---' && " + cmds[4] + \
           " && echo '---OVERLAY---' && " + cmds[5]

child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no root@{host} {full_cmd}', timeout=120)
child.expect('[Pp]assword:', timeout=15)
child.sendline(password)
child.expect(pexpect.EOF, timeout=120)
output = child.before.decode('utf-8', errors='replace')
print(output)
print(f"\nEXIT_CODE: {child.exitstatus}")
sys.exit(child.exitstatus or 0)
