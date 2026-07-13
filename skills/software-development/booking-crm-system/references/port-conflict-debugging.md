# Port Conflict Debugging (zombie processes)

When the server fails to start with `[Errno 98] Address already in use` but no python process is visible:

## Diagnosis flowchart

```
ERROR: [Errno 98] error while attempting to bind on address ('0.0.0.0', 8110)
```

### 1. Try to connect — check what's listening

```python
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
result = s.connect_ex(('127.0.0.1', 8110))
print(f'Connect: {result} (0=ok)')  # 0 = something IS listening
s.close()
```

### 2. Check if port appears in /proc/net/tcp

```bash
# 8110 hex = 0x1FAA
cat /proc/net/tcp | grep "1FAA"
```

If NOT found but connect succeeds: it's an IPv6 socket or a zombie in TIME_WAIT state.

### 3. Check both IPv4 and IPv6

```python
import socket
for family, name in [(socket.AF_INET6, 'IPv6'), (socket.AF_INET, 'IPv4')]:
    s = socket.socket(family, socket.SOCK_STREAM)
    try:
        s.bind(('::' if family == socket.AF_INET6 else '0.0.0.0', 8110))
        print(f'{name}: free')
        s.close()
    except OSError as e:
        print(f'{name}: {e}')
```

### 4. Quick kill — `fuser` (preferred, one-liner)

```bash
fuser -k 8110/tcp   # kills any process holding the port
fuser 8110/tcp      # verify — returns nothing if port is free
```

This is simpler and more reliable than iterating /proc manually. `fuser` kills ALL processes using the port, including orphaned children.

### 5. Fallback — kill everything manually

```python
import os, signal
for pid_dir in os.listdir('/proc'):
    if not pid_dir.isdigit(): continue
    try:
        cmd = open(f'/proc/{pid_dir}/cmdline', 'rb').read().decode('utf-8', errors='replace')
        if '8110' in cmd or 'server.py' in cmd:
            os.kill(int(pid_dir), signal.SIGKILL)
    except: pass
```

### 6. Restart race condition trap

When the background process notification fires saying "exited (exit code 3, EADDRINUSE)" and you kill + restart, the notification is from the OLD process that failed. The NEW process may still be starting. Workflow:

```bash
fuser -k 8110/tcp          # kill old holder
sleep 1                    # wait for kernel to release
fuser 8110/tcp || echo ok  # verify free
# then restart server
```

If skipping the verification (`fuser 8110/tcp || echo ok`), the new server may hit the same EADDRINUSE error again because the old pid's TIME_WAIT state hasn't cleared on all interfaces.

### 7. If still blocked

Or use a DIFFERENT port temporarily:

```python
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
s.bind(('', 8111))  # different port
```

### Root cause: background process mismatch

The most common cause of this in Hermes is starting the server with two different python binaries:

- **Foreground/terminal(`background=true`)**: uses whatever `python3` resolves to in the HERMES session
- **`execute_code` with `subprocess.Popen`**: uses the python specified explicitly
- **Cron watcher**: uses the python from the script's shebang

When a server started by one method crashes, the orphan python holds the port. The new process (from a different method) can't bind. **Solution:** Always use `/opt/hermes/.venv/bin/python3` explicitly as the absolute path, and kill ALL matching processes when restarting.
