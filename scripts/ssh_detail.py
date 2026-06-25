#!/opt/hermes/.venv/bin/python
import pexpect
import sys

host = "91.132.57.16"
password = "@ceTenn1s"

# Use heredoc on remote to avoid quoting hell
cmd = """bash -c 'echo "---CONTAINERS---" && docker ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Size}}\t{{.Status}}" && echo "---IMAGES---" && docker images && echo "---VOLUMES---" && docker volume ls -q | while read v; do echo -n "$v: "; docker run --rm -v $v:/vol alpine du -sh /vol 2>/dev/null | cut -f1; done && echo "---DISK---" && df -h /'"""


child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no root@{host} {cmd}', timeout=120)
child.expect('[Pp]assword:', timeout=15)
child.sendline(password)
child.expect(pexpect.EOF, timeout=120)
output = child.before.decode('utf-8', errors='replace')
print(output)
print(f"\nEXIT_CODE: {child.exitstatus}")
sys.exit(0)
