---
name: linux-memory-diagnostics
description: Investigate "RAM is full / 90% used" complaints on Linux servers. Distinguish real process memory from Linux page cache (buff/cache), identify memory hogs, and verify VPS memory allocation.
---

# Linux Memory Diagnostics

Use when a user reports "RAM is X% full" or "memory usage is too high" on a Linux server. The most common cause is misunderstanding Linux page cache — this skill walks through proper diagnosis.

## Sequence

### 1. Initial overview
```bash
free -h
```

Key columns to interpret:
- **total** — total physical RAM
- **used** — memory *currently* in use by processes + cache. **This includes buff/cache**
- **free** — truly unused memory (usually tiny — this is normal)
- **buff/cache** — Linux page cache + dentry/inode cache + slab. **This is NOT wasted** — it's temporary and freed on demand
- **available** — **THIS is the real answer**: how much memory is actually available for new allocations. If this is >50% of total, there's no problem

> **🚩 Common pitfall**: `free -h` shows `used: 7.2G / 7.8G` → user panics. But `available: 5.6G` tells the real story. Always report `available`, not `used + buff/cache`.

### 2. Detailed meminfo
```bash
cat /proc/meminfo
```

Key fields:
- `MemTotal` — total RAM in kB
- `MemAvailable` — the real free-for-apps figure
- `Cached` — page cache (file data cached in memory)
- `Buffers` — raw disk block buffers
- `SReclaimable` — slab cache that can be reclaimed (dentries, inodes)
- `Slab` = `SReclaimable` + `SUnreclaim` (total kernel object cache)
- `AnonPages` — anonymous (non-file-backed) pages = actual private memory
- `Shmem` — shared memory + tmpfs
- `SwapTotal` / `SwapFree` — swap space
- `Committed_AS` — total committed address space (overcommit)

Cheat sheet for common "90%" scenarios:
| Scenario | Diagnosis |
|---|---|
| High used, high buff/cache, high available | **Normal** — Linux is caching. Nothing to fix |
| High used, low buff/cache, low available | **Real memory pressure** — find the hog |
| High swap usage | **Real pressure** — need more RAM or kill processes |
| High SUnreclaim (kernel slab) | Possible kernel memory leak — check with `slabtop` |

### 3. Process-level memory hogs
```bash
ps aux --sort=-%mem | head -20
```

Column `%MEM` shows percentage of total RAM per process. Column `RSS` is resident set size in kB (actual physical RAM used).

For a cleaner view:
```bash
ps aux --sort=-%rss 2>/dev/null | head -20
```
(Older `ps` versions don't support `%rss` — use `%mem` as fallback.)

### 4. Docker container memory
If Docker is running:
```bash
docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}\t{{.MemPerc}}'
```

Cross-reference host processes with container processes — the same app may appear in both `ps aux` and `docker stats`.

### 5. Swap assessment

```bash
swapon --show   # List swap files/partitions + usage
```

Swap interpretation:
| Swap usage | Diagnosis |
|---|---|
| < 100 MiB used | **No memory pressure** — swap is just precautionary. Don't add more swap |
| 10-50% of swap used | **Mild pressure** — monitor; may benefit from more RAM |
| > 50% of swap used | **Real memory pressure** — need more RAM or kill processes |
| 100% swap used + high I/O wait | **Thrashing** — urgent action needed |

**Common pitfall**: Users often ask to add swap when RAM seems high. But if `available` is > 50% of total and swap usage is near-zero, adding swap doesn't help — the system isn't paging. Diagnose first, swap second.

### 5a. 🚩 Critical pattern: Swap-induced system CPU (sy)

This is one of the most overlooked causes of "high load" on low-RAM servers.

**The triad:**
| Signal | What it means |
|---|---|
| **Load average high** (> 4× cores) | Processes are queued |
| **User CPU (us) low** (< 30%) | Apps aren't actually computing |
| **System CPU (sy) high** (> 30-40%) | **⚠️ Kernel is thrashing — likely swap** |

When swap is active, the kernel spends CPU time:
- Scanning memory for pages to evict (kswapd)
- Handling page faults when swapped-out pages are accessed
- Managing page table entries
- All of this shows up as **sy (system) CPU**, NOT as us (user) or wa (I/O wait)

**How to check:**
```bash
# 1. CPU breakdown — look for sy > 30%
top -bn1 | head -5
# Expected: %Cpu(s): 20 us, 50 sy, ... → sy at 50% = swap thrashing

# 2. Cross-reference with swap
free -h
# If sy > 30% AND swap used > 0 → swap thrashing confirmed

# 3. (Optional) kswapd — the kernel swap daemon
ps aux | grep kswapd | grep -v grep
```

**Common misdiagnosis:** User reports "high load" (load average 15+), you check CPU and see 3% user CPU. Intuition says "not CPU-bound, must be I/O wait." But `iowait` (wa) is 0%. The answer is **system CPU from swap** — the kernel is busy, not the disk.

**Fix (immediate, no reboot):**
```bash
# Step 1: Clear swap back to RAM
swapoff -a && swapon -a
```
This moves all swapped-out pages back into RAM (freeing cache as needed). After this, sy CPU should drop significantly within seconds.

⚠️ **Prerequisite:** `MemAvailable` must be greater than swap used, otherwise `swapoff -a` will fail with "Cannot allocate memory". If it fails, kill memory-hogging processes first.

**Fix (persistent):**
```bash
# Tell kernel to swap less aggressively (default is 60)
sysctl vm.swappiness=10
echo 'vm.swappiness=10' >> /etc/sysctl.conf
```

**When swapoff/swapon isn't available in a container:**
Container environments often lack `swapoff`/`swapon` (not in `$PATH` or `Not superuser` inside the container). Workaround via SSH to the Docker host:
```bash
# Find swapoff (it's usually at /sbin/ but not in PATH inside container)
ls /sbin/swapoff /usr/sbin/swapoff 2>/dev/null

# If run from inside container gives "Not superuser":
ssh -i <key> root@<host_ip> "swapoff -a && swapon -a"
```

After clearing swap, the sy CPU should drop from 40-50% down to 10-20% within seconds. Load average follows more slowly (1-2 minutes lag).

### 6. Follow-up: disk diagnostics

When memory is fine but the server still feels constrained or the user reports disk problems, investigate disk:

```bash
df -h                    # Overall filesystem usage
du -sh /* 2>/dev/null | sort -rh | head -20   # Top-level disk hogs
sudo du -sh /var/lib/docker/*/ 2>/dev/null | sort -rh | head -10  # Docker internals
```

If Docker is the culprit (common with 80%+ disk usage):

```bash
docker system df        # See reclaimable space by type
docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Size}}'  # Find stopped containers
docker images           # Find unused/old images
```

Cleanup commands:
```bash
docker container rm <stopped-container-name>   # Remove stopped containers (often GBs)
docker image rm <old-image>                     # Remove unused images
docker system prune -f                          # Remove all unused data
docker volume prune -f                          # Remove unused volumes
```

### 7. SSH into host from Hermes container

When Hermes Agent runs in Docker and needs to inspect the host, sshpass is usually unavailable and apt is blocked by container constraints. Workaround using Python pexpect via the Hermes venv:

```bash
uv pip install pexpect   # Into Hermes venv at /opt/hermes/.venv/
```

Then write a Python script (in /opt/data/scripts/ for reuse):

```python
import pexpect
host = "host_ip"
password = "password"
cmd = "docker system df"
child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no root@{host} {cmd}', timeout=60)
child.expect('[Pp]assword:', timeout=15)
child.sendline(password)
child.expect(pexpect.EOF, timeout=60)
print(child.before.decode('utf-8', errors='replace'))
```

Run with: `/opt/hermes/.venv/bin/python script.py`

**Quoting trick**: For complex multi-command SSH calls, wrap in bash -c to avoid nested-quote hell:
```python
cmd = """bash -c 'docker ps -a --format "table {{.Names}}\t{{.Status}}" && df -h /'"""
```

For reusable scripts, save to /opt/data/scripts/.

### 8. Verify RAM allocation (VPS / VMs)
On virtual machines, the VPS provider controls the actual RAM. To check what the OS sees:
```bash
hostnamectl   # Virtualization: kvm = KVM VM
free -h       # Shows what the OS sees
```

> **🚩 Pitfall**: `dmidecode -t memory` on VMs shows virtual/emulated hardware info, not real DIMMs. On KVM it often says "Red Hat" / "2 GB" regardless of actual allocation. Trust `free -h`, not dmidecode.

If the user says they increased RAM but `free -h` still shows the old value:
- **KVM/QEMU hotplug** may require a VM reboot to take effect
- In Proxmox/Xen: change in the hypervisor panel, then **restart the VM**
- Some configurations support memory hotplug without reboot, but Ubuntu 22.04 on KVM needs a reboot

## Interpretation template

When presenting results to the user, structure like this:

```
### Current state
- Total: X GiB
- Used by processes: X GiB
- Available: X GiB (XX% free)
- Buff/cache: X GiB (Linux page cache — normal)

### Top memory consumers
1. Process/container — X MB — what it is
2. ...

### Verdict
- [No issue] / [Real memory pressure] / [Check VPS allocation]
```

## Common pitfalls

| Pitfall | Problem | Fix |
|---|---|---|
| Reporting `used` from `free -h` | Includes buff/cache → shows falsely high usage | Report `available` instead |
| Ignoring Docker containers | Host `ps aux` misses container-internal memory | Always run `docker stats --no-stream` too |
| Trusting `dmidecode` on VMs | Shows virtual hardware, not real | Use `free -h` for real totals |
| Not checking swap | Low swap usage = fine; high swap = real pressure | `swapon --show` |
| Thinking "free=0" means no RAM left | Linux aggressively caches — small `free` is normal | Check `available` |
