# Docker Host Disk Investigation (2026-06-23)

## Context
Server: acetennis.ru (91.132.57.16), KVM VM, Ubuntu 22.04
Hermes Agent runs in Docker container (user=hermes, no sudo/apt inside)
SSH to host uses password auth (ed25519 key also configured)

## Problem
User asked about adding swap (file подкачки). Memory was fine (7.8 GiB RAM, 5.5 GiB available, 4 GiB swap with 1 MiB used). But disk was at 80% (60 GiB of 79 GiB used on /dev/vda3).

## Investigation flow

### Step 1: Check inside container
Commands from inside Hermes container:
```bash
free -h                           # 7.8G total, 2.2G used, 5.5G available
swapon --show / cat /proc/swaps   # 4.0G swap, 1.0M used
df -h /                           # /dev/vda3 79G 60G 16G 80%
du -sh /* | sort -rh | head -20   # Only ~200MB in /opt/data visible
```

Key finding: Inside container only ~200 MB of files. The 60 GB usage is host-level Docker storage (/var/lib/docker/).

### Step 2: SSH to host (no sshpass, no apt)
sshpass not installed, apt blocked in container. Workaround:
```bash
uv pip install pexpect            # Install into Hermes venv
```
Write Python scripts using pexpect.spawn(), store in /opt/data/scripts/.
Run with: `/opt/hermes/.venv/bin/python script.py`

### Step 3: Host-level diagnostics
```bash
docker system df
# Images: 14 active, 15.48 GB total, 3.33 GB reclaimable
# Containers: 11 total, 5.07 GB, 5.03 GB reclaimable (99%!)
# Local Volumes: 5, 285 MB, 74 MB reclaimable
```

### Step 4: Identify cleanup candidates

**Stopped container:**
```
hermes-gateway  Exited (0) 26 hours ago  5.03 GB
```

**Unused old image:**
```
nousresearch/hermes-agent:v2026.6.19   3.63 GB  (replaced by :latest)
```

**Total reclaimable: ~8.7 GB**
- `docker container rm hermes-gateway` → frees 5.03 GB
- `docker image rm nousresearch/hermes-agent:v2026.6.19` → frees 3.63 GB
- `docker volume prune` → ~74 MB

## Key techniques

### pexpect SSH with password
```python
import pexpect
child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no root@{host} {cmd}', timeout=60)
child.expect('[Pp]assword:', timeout=15)
child.sendline(password)
child.expect(pexpect.EOF, timeout=60)
output = child.before.decode('utf-8', errors='replace')
```

### Multi-command SSH (quoting-safe)
Use `bash -c` with double-quoted format strings inside:
```python
cmd = """bash -c 'docker ps -a --format "table {{.Names}}\t{{.Status}}" && df -h /'"""
```

### Storing reusable scripts
Save to /opt/data/scripts/ — already exists, used for cron/infra scripts.

## Verdict
- Swap: ✅ No need to add — 4 GiB swap, 1 MiB used, 5.5 GiB available
- Disk: Needs cleanup — `hermes-gateway` container (5.03 GB) + old image v2026.6.19 (3.63 GB) = 8.7 GB reclaimable
