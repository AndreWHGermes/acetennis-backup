#!/opt/data/venv/bin/python3
"""Simple SSH executor using pexpect."""
import pexpect
import sys
import re

HOST = "91.132.57.16"
PASSW = "@ceTenn1s"
USER = "root"

def ssh_cmd(command):
    child = pexpect.spawn(
        f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 {USER}@{HOST} '{command}'",
        encoding='utf-8', timeout=30
    )
    i = child.expect(['password:', pexpect.TIMEOUT], timeout=10)
    if i == 0:
        child.sendline(PASSW)
    child.expect(pexpect.EOF, timeout=30)
    output = child.before.strip() if child.before else ""
    return output

cmd = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else "hostname"
result = ssh_cmd(cmd)
print(result)
