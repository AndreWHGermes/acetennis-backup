# Post-Crash Hardening: Preventing Recurrence

After investigating a crash (use `references/crash-forensic-analysis.md`), harden the system to prevent it from happening again.

## Quick hardening checklist

Run these after any crash where load or resource exhaustion was the root cause.

### 1. Check container CPU limits (MOST COMMON ROOT CAUSE)

Inside the Hermes container:
```bash
cat /sys/fs/cgroup/cpu.max
```

- `max 100000` = **NO CPU LIMIT** — the container can consume all host cores
- `N 100000` where N < host cores = **limited** (good)

Also check from the host:
```bash
ssh root@<host> "docker inspect hermes --format '{{json .HostConfig}}'" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'NanoCpus={d.get(\"NanoCpus\",0)} ({d.get(\"NanoCpus\",0)/1e9} CPUs)')
print(f'Memory={d.get(\"Memory\",0)} ({d.get(\"Memory\",0)/1024/1024:.0f} MB)')
print(f'MemorySwap={d.get(\"MemorySwap\",0)} ({d.get(\"MemorySwap\",0)/1024/1024:.0f} MB)')
"
```

- NanoCpus=0 → no CPU limit
- Memory=0 → no memory limit

### 2. Apply CPU + memory limits without restarting

```bash
# First check current swap setting (to avoid the --memory-swap pitfall)
ssh root@<host> "docker inspect hermes --format '{{.HostConfig.MemorySwap}}'"

# Set both CPU and memory together
# KEY PITFALL: --memory-swap MUST be set when --memory is set, or Docker rejects it
# Use equal values to disable swap extension (process dies on OOM instead of swapping)
ssh root@<host> "docker update --cpus='2.5' --memory='6G' --memory-swap='6G' hermes"

# Verify
ssh root@<host> "docker inspect hermes --format '{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}'"
```

Recommended limits for a 4-core / 8GB host:
| Host spec | CPU limit | Memory limit | Reason |
|-----------|-----------|-------------|--------|
| 4 cores, 8GB | 2.5 CPUs | 6GB | Leaves 1.5 cores + 2GB for host OS + other containers |
| 2 cores, 4GB | 1.5 CPUs | 3GB | Leaves breathing room; Hermes can't use last half-core |
| 8 cores, 16GB | 4 CPUs | 12GB | Larger headroom for burst, still protects host |

### 3. Apply limits to dashboard container (if running)

```bash
ssh root@<host> "docker update --cpus='1.0' --memory='1G' --memory-swap='1G' hermes-dashboard 2>/dev/null" || echo "no dashboard container"
```

### 4. Persist limits in docker-compose.yml

Edit the compose file used to start the container. For Hermes:
```yaml
services:
  gateway:
    deploy:
      resources:
        limits:
          cpus: "2.5"
          memory: 6G
        reservations:
          cpus: "0.5"
          memory: 2G
```

Note: `docker update` changes are lost on container recreation. The compose file ensures limits survive `docker compose down && up`.

### 5. Install load-guard.sh (proactive task gating)

Copy to `~/.hermes/scripts/load-guard.sh`:

```bash
# Place in /opt/data/scripts/load-guard.sh and symlink to ~/.hermes/scripts/
chmod +x /opt/data/scripts/load-guard.sh
ln -sf /opt/data/scripts/load-guard.sh ~/.hermes/scripts/load-guard.sh
```

**What it does:**
- Checks `/proc/loadavg` 1-minute load
- Counts Hermes gateway processes
- Returns exit code: 0=🟢 green, 1=🟡 yellow, 2=🔴 red

**How to use in scripts:**
```bash
if ! /opt/data/scripts/load-guard.sh; then
    echo "System overloaded — skipping"
    exit 1
fi
```

**Thresholds (configurable at top of script):**
- 🟢 Green: load < 3.0 AND < 3 Hermes processes
- 🟡 Yellow: load 3.0-5.0 OR 3-4 Hermes processes
- 🔴 Red: load > 5.0 OR ≥ 5 Hermes processes

### 6. Add load-watchdog.sh as passive monitor

Create a no_agent cron job running every 5 minutes:

```
cronjob action=create name="📊 Load Watchdog" schedule="every 5m" script="load-watchdog.sh" no_agent=true
```

This writes to `/opt/data/logs/load-watchdog.log` with JSON state each run. Silent when load is normal; logs warnings when levels reach yellow/red.

### 7. Update system-maintenance.sh to use load-guard

Replace inline load checks with the unified guard:

```bash
# Old approach (inline load check)
LOAD=$(cat /proc/loadavg | awk '{print $1}')

# New approach (unified via load-guard.sh)
LOAD_GUARD=$(bash /opt/data/scripts/load-guard.sh 2>/dev/null || true)
LOAD_LEVEL=$(echo "$LOAD_GUARD" | python3 -c "import sys,json; print(json.load(sys.stdin).get('level','green'))" 2>/dev/null || echo "green")
```

### 8. Fix broken cron jobs after restart

After a crash, scripts referenced by cron jobs may be missing. Run:

```bash
cronjob action=list | python3 -c "
import sys, json
data = json.load(sys.stdin)
for j in data.get('jobs', []):
    s = j.get('last_status', '?')
    n = j.get('name', '?')
    sc = j.get('script', '')
    err = j.get('last_error', '')
    if s == 'error':
        print(f'❌ {n} — {sc}: {err}')
"
```

Common fixes:
- "Script not found" → create stub or remove the cron job
- "Broken pipe" → transient network error (retry on next schedule)
- "File exists" → lock contention after restart (clean up lock files)

### 9. Host-level diagnostics (systemd-udevd)

If the host shows `systemd-udevd` at >10% CPU with multiple children:

```bash
# Check what's flooding udev events
ssh root@<host> "udevadm monitor"  # Watch for rapid add/remove events

# Check daemon logs
ssh root@<host> "journalctl -u systemd-udevd --since '10 min ago' --no-pager"

# Quick reset (may break the loop)
ssh root@<host> "systemctl restart systemd-udevd"
```

### 10. Docker Swarm restart loops

If Docker daemon is at 35%+ CPU because Swarm keeps trying to restart services with bad configs:

```bash
# List services with errors
ssh root@<host> "docker service ls"

# Remove dead services (after confirming they're not needed)
ssh root@<host> "docker service rm <failing_service_name>"
```

The daemon wastes significant CPU on failed `docker service update` → container create → mount check → fail cycles.

## Post-hardening verification

```bash
# 1. Verify limits are active
ssh root@<host> "docker inspect hermes --format 'cpus={{.HostConfig.NanoCpus}} mem={{.HostConfig.Memory}}'"

# 2. Test load-guard
/opt/data/scripts/load-guard.sh && echo "LOAD OK" || echo "LOAD WARNING"

# 3. Check load-watchdog log
tail -5 /opt/data/logs/load-watchdog.log

# 4. Verify system-maintenance runs without "load skipped" spam
tail -3 /opt/data/state/system-maintenance.log

# 5. Confirm no cron jobs are errored
cronjob action=list | python3 -c "
import sys, json
data = json.load(sys.stdin)
errs = [j for j in data.get('jobs',[]) if j.get('last_status')=='error']
print(f'{len(errs)} errored jobs')
for j in errs:
    print(f'  ❌ {j.get(\"name\",\"?\")}: {j.get(\"last_error\",\"?\")}')
"
```
