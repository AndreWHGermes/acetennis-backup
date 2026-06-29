#!/usr/bin/env python3
"""Execute a command on remote host via SSH with password."""
import subprocess
import sys
import os

host = "root@91.132.57.16"
password = "@ceTenn1s"
command = sys.argv[1] if len(sys.argv) > 1 else "hostname"

# Use ssh with sshpass via a temporary approach
# Write password to a temp file
with open("/tmp/ssh_pass", "w") as f:
    f.write(password)

os.chmod("/tmp/ssh_pass", 0o600)

# Use ssh with expect-style approach via python
script = f"""
import subprocess, os, sys

cmd = "ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 {host} {command!r}"
proc = subprocess.Popen(
    cmd, shell=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, 
    stderr=subprocess.PIPE
)

# Send password when prompted
import select, time
output = b""
password_sent = False

while True:
    reads, _, _ = select.select([proc.stdout, proc.stderr], [], [], 0.5)
    for r in reads:
        data = r.read1(4096)
        if data:
            output += data
            if not password_sent and b"password" in data.lower():
                proc.stdin.write(password.encode() + b"\\n")
                proc.stdin.flush()
                password_sent = True
    
    if proc.poll() is not None:
        # Drain remaining
        try:
            remaining, _ = proc.communicate(timeout=2)
            output += remaining
        except:
            pass
        break

print(output.decode(errors='replace'))
sys.exit(proc.returncode)
"""

# Run the python script
result = subprocess.run(
    [sys.executable, "-c", script.format(host=host, command=command.replace("'", "'\\\\''"))],
    capture_output=True, text=True, timeout=30
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
sys.exit(result.returncode)
