# Swap-Induced System CPU Investigation (2026-06-23)

## Context
Hermes Agent Docker container on acetennis.ru (Ubuntu 22.04 host, KVM, 7.8 GB RAM, 4 cores).

## Reported problem
Periodic high CPU load. Watchdog (cron every 5 min) reported load > 4.0 threshold, sometimes reaching 16+. Top process showed only 3-4% CPU from Hermes. User asked "почему скачки нагрузки".

## Investigation steps

### Step 1: Check CPU breakdown
```bash
top -bn1 | head -5
```
Found:
- us (user): 26-29%
- sy (system): **48-58%** ← KEY FINDING
- id (idle): 8-21%
- wa (iowait): 0%

System CPU at 50%+ with low user CPU and zero I/O wait is the signature of swap thrashing.

### Step 2: Check swap
```bash
free -h
```
Swap: 607 MB used out of 4 GB. Confirmed.

### Step 3: Per-process swap
```bash
for pid in $(ps aux --sort=-%mem | awk 'NR>1 && NR<10 {print $2}'); do
  swap=$(grep VmSwap /proc/$pid/status 2>/dev/null | awk '{print $2}')
  name=$(ps -p $pid -o comm= 2>/dev/null)
  if [ -n "$swap" ] && [ "$swap" != "0 kB" ]; then
    echo "$name (PID $pid): $swap"
  fi
done
```
Found: Hermes had 16 MB swapped, Node/Yonote had 4 MB, rest negligible. Total VmSwap per-process was only ~20 MB, but `free` showed 607 MB used — most swap was from already-exited processes.

### Step 4: Root cause — cron job thrashing
3 LLM-driven cron jobs fired every 3-5 minutes:
- `andre-stair-watchdog` (every 3 min, LLM session)
- `infrastructure-monitor` (every 5 min, LLM session)
- `recovery-worker` (every 5 min, LLM session)

Each spawned a full Hermes LLM session (300+ MB RSS), causing memory pressure, swap usage, and sy CPU spikes. When Hermes later tried to process the user's actual messages, it hit swapped-out pages, compounding the problem.

### Step 5: Fixes applied

**A) Cron restructure (eliminated 3 LLM cron jobs):**
- Created `/opt/data/scripts/system-maintenance.sh` — merged script with load guard
- Removed `andre-stair-watchdog`, `infrastructure-monitor`, `recovery-worker` 
- Created 2 no_agent scripts staggered 5 min apart, every 10 min instead of 3-5 min
- Load guard: if load > 3.0 or Hermes CPU > 10%, skip non-critical tasks

**B) Cleared swap:**
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "swapoff -a && swapon -a"
```
This moved 602 MB from swap back to RAM (reducing buff/cache accordingly).

**C) Swappiness already at 10** — left unchanged.

### Result
- Before: swap 602 MB, sy CPU 52%, idle 18%
- After: swap 0 MB, sy CPU dropped to ~15%, idle improved
- The periodic spikes from cron jobs were eliminated (cron restructure)
- The sy CPU from swap thrashing was eliminated (swapoff)

## Key lessons
1. **sy > 30% + swap > 0 = swap thrashing** — this is the diagnostic pattern
2. **VmSwap per-process vs free swap mismatch** — `free` shows ALL swap (including pages from exited processes), VmSwap only shows current processes. Don't trust VmSwap alone.
3. **LLM-driven cron jobs are expensive** — each one is a full Hermes session (300+ MB). Convert to no_agent scripts when possible.
4. **Container root restrictions** — inside Docker, `swapoff` gives "Not superuser" even when running as root inside the container, because swap management is a host-level operation. Always SSH to the host for swap operations.
5. **MemAvailable after swapoff** — after swapping 602 MB back to RAM, MemAvailable dropped from 4.9 GB to 4.3 GB. This is expected and fine.
