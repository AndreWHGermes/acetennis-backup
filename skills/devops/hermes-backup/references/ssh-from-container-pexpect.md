# SSH from Docker Container via pexpect

When `sshpass` is not installed and you lack `sudo`/`apt-get` inside the container, use Python's `pexpect` library to automate SSH password entry.

## Install pexpect (inside container)

```bash
# Hermes uses uv
uv pip install pexpect
```

## Basic SSH with password

```python
import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no root@SERVER_IP',
    timeout=20,
    encoding='utf-8'
)

try:
    child.expect_exact('password: ', timeout=15)
    child.sendline('YOUR_PASSWORD')
    i = child.expect_exact(['#', '$', 'Permission denied'], timeout=10)
    
    if i == 0 or i == 1:
        print("✅ Connected")
        child.sendline('hostname')
        child.expect_exact(['#', '$'], timeout=5)
        print(child.before)
    else:
        print("❌ Permission denied")
except Exception as e:
    print(f"Error: {e}")
finally:
    child.close()
```

## Running multiple commands

```python
child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=no -o PreferredAuthentications=password root@SERVER_IP',
    timeout=20, encoding='utf-8'
)
child.expect_exact('password: ', timeout=15)
child.sendline('PASSWORD')

# Wait for shell prompt
child.expect_exact(['#', '$'], timeout=10)

# Run commands
child.sendline('echo START && ls -la /root/ && df -h && echo END')
child.expect_exact('END', timeout=15)
output = child.before
print(output)

child.sendline('exit')
child.close()
```

## Handling MaxStartups (connection reset)

If the server closes connections with `kex_exchange_identification: Connection closed by remote host` and `Exceeded MaxStartups` in debug output:

```python
# Wait before retrying
import time
time.sleep(60)  # Wait 60 seconds
# Then retry the connection
```

## Transferring files without scp

Use host-side copy via SSH instead:

```python
# On remote host, copy file to a location that's mounted into the container
ssh ... "cp /root/.hermes/state.db /opt/data/state.db && chown 10000:10000 /opt/data/state.db"
```

## SSH key setup (one-time)

Generate a key pair and ask the user to add the public key to `~/.ssh/authorized_keys`:

```python
import subprocess
subprocess.run(['ssh-keygen', '-t', 'ed25519', '-f', '/path/to/.ssh/id_ed25519', '-N', ''], check=True)

# Show the public key
with open('/path/to/.ssh/id_ed25519.pub') as f:
    print(f.read())
```

User command to install:
```bash
mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo 'PUBLIC_KEY' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys
```
