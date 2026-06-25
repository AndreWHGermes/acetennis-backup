# Crash Forensic Analysis

How to reconstruct what happened when Hermes Agent container crashes or experiences prolonged downtime. Use this after a user reports "system was down last night" or "I lost access".

## Phase 1: Timeline reconstruction

### 1A. Container boot log

Shows every time the container registered/started/stopped, and which profiles were loaded:

```bash
cat /opt/data/logs/container-boot.log
```

Look for:
- `prior_state=stopped` → clean shutdown (normal restart)
- `prior_state=draining` → gateway was still draining when container was killed (abnormal)
- Sudden jumps between timestamps → downtime duration

Example read:
```
2026-06-23 11:27:00 profile=default prior_state=draining action=registered
2026-06-23 13:02:45 profile=default prior_state=draining action=registered
```
→ **1h35m gap** where the container was unregistered (downtime).

### 1B. Gateway shutdown diagnostics

When the gateway receives SIGTERM, it dumps diagnostic info to `/opt/data/logs/gateway-shutdown-diag.log`:

```bash
cat /opt/data/logs/gateway-shutdown-diag.log
```

Each entry contains:
- **Timestamp** (ISO 8601, Z=UTC)
- **Load average** (`/proc/loadavg`) — critical: load > 20 on a 4-core system means the host was **overwhelmed**
- **ps auxf** — snapshot of all processes at shutdown moment
- **dmesg** — OOM killer output (if any)

Key patterns:
- `loadavg_1m=41.76` at shutdown → host was dying, container likely killed by OOM or s6 timeout
- Empty `dmesg (oom/killed)` section → no OOM kill detected inside container (the kill happened at host level or was CPU-based, not memory-based)
- `hermes gateway restart` in the ps tree → someone/something issued a restart command which triggered cascading SIGTERMs

### 1C. Gateway exit diagnostics

Sequence of gateway process starts and exits in JSON format:

```bash
cat /opt/data/logs/gateway-exit-diag.log
```

Each line is a JSON event. Key tags:
- `gateway.start` — gateway began, includes PID and `replace` flag
- `asyncio.run.returned` — event loop finished
- `gateway.exit_nonzero` — gateway exited with error code
- `atexit.hook` — cleanup hook ran

Loop detection: multiple `gateway.start` → `exit_nonzero` → `gateway.start` within seconds signals a **crash loop**. The `replace` flag indicates whether `--replace` mode was used (new process kills old one).

### 1D. Session gap analysis in state.db

Query the `sessions` table for time gaps > threshold:

```python
import sqlite3, datetime
db = sqlite3.connect('/opt/data/state.db')
c = db.cursor()
c.execute('SELECT started_at FROM sessions ORDER BY started_at')
rows = [r[0] for r in c.fetchall()]
gaps = [(prev, r, r-prev) for prev, r in zip(rows, rows[1:]) if (r - prev) > 7200]  # 2h
for g in gaps:
    print(f'GAP {datetime.datetime.fromtimestamp(g[0])} -> '
          f'{datetime.datetime.fromtimestamp(g[1])} ({g[2]/3600:.1f}h)')
db.close()
```

Gaps > 2h indicate potential crash/outage events.

## Phase 2: Determining the trigger

### 2A. Was it a CPU kill?

High load avg (> 20-30 on 4-core) alone won't kill a container unless:
- Load caused s6-supervise to time out waiting for the gateway to respond
- Load prevented new process spawning (fork bomb protection)
- s6-rc service timeout triggered forced restart

Evidence:
- `loadavg_1m=41` in shutdown diag + `ps aux` shows mostly idle processes → load was from the **host**, not the container
- s6-supervise shows `SIGTERM` sent to gateway without a manual restart command in the tree

### 2B. Was it an OOM kill (inside container)?

Evidence:
- `dmesg | grep -i 'oom\|killed process\|out of memory'` has matches → kernel killed processes
- Gateway RSS > memory limit before crash

### 2C. Was it a Docker-level kill (from host)?

The container just disappears from `ps` — no shutdown diag written. Check:

```bash
# From the host:
ssh root@host "docker inspect <container_name> --format '{{.State.ExitCode}} {{.State.FinishedAt}} {{.State.OOMKilled}}'"
```

Exit code:
- 0 = clean exit
- 137 = SIGKILL (OOM killer or `docker kill`)
- 143 = SIGTERM (graceful shutdown request)

### 2D. Was it a manual restart?

Evidence in shutdown diag: the `ps aux` tree shows a `hermes gateway restart` or `kill` command issued by an agent.

Check the errors.log for the timeframe:

```bash
grep '2026-06-23 13:' /opt/data/logs/errors.log | grep -i 'restart\|kill\|SIGTERM' | head -10
```

## Phase 3: Post-crash integrity check

### 3A. State DB health

```bash
python3 -c "
import sqlite3
c = sqlite3.connect('/opt/data/state.db')
print('Integrity:', c.execute('PRAGMA integrity_check').fetchone()[0])
print('Journal:', c.execute('PRAGMA journal_mode').fetchone()[0])
print('Sessions:', c.execute('SELECT count(*) FROM sessions').fetchone()[0])
print('Messages:', c.execute('SELECT count(*) FROM messages').fetchone()[0])
c.close()
"
```

Results:
- `integrity_check` = "ok" → DB survived the crash
- Sessions and message counts — compare with pre-crash expectations
- Journal mode = "wal" → crash-safe write-ahead logging

### 3B. Recovery files

Check for auto-generated recovery snapshots:

```bash
ls -la /opt/data/state.db.recovered*
```

Empty (0-byte) recovery files = **good** — no recovery was needed because state.db was consistent at shutdown.

### 3C. FTS5 (session search) index

FTS5 indexes may become empty (0 rows) after a crash if they were being rebuilt when the container went down:

```bash
python3 -c "
import sqlite3
c = sqlite3.connect('/opt/data/state.db')
try:
    r = c.execute('SELECT count(*) FROM messages_fts_data').fetchone()
    print(f'FTS5 data rows: {r[0]}')
except:
    print('FTS5: NOT AVAILABLE')
c.close()
"
```

If FTS5 has 0 rows despite messages existing in the DB, the search will return no results. To fix:

```python
# Rebuild FTS5 index — run once, then restart gateway
import sqlite3
db = sqlite3.connect('/opt/data/state.db')
c = db.cursor()

# Drop and recreate FTS5 virtual tables
c.execute("DROP TABLE IF EXISTS messages_fts")
c.execute("DROP TABLE IF EXISTS messages_fts_data")
c.execute("DROP TABLE IF EXISTS messages_fts_idx")
c.execute("DROP TABLE IF EXISTS messages_fts_content")
c.execute("DROP TABLE IF EXISTS messages_fts_docsize")
c.execute("DROP TABLE IF EXISTS messages_fts_config")

# Recreate the FTS5 table with the same schema as original
c.execute("""
    CREATE VIRTUAL TABLE messages_fts USING fts5(
        content,
        content=messages,
        content_rowid=id,
        tokenize='trigram'
    )
""")
db.commit()
# Rebuild the index from messages
c.execute("INSERT INTO messages_fts(rowid, content) SELECT id, content FROM messages")
db.commit()
print(f"Rebuilt FTS5: {c.execute('SELECT count(*) FROM messages_fts_data').fetchone()[0]} rows")
db.close()
```

### 3D. Profile integrity

```bash
ls /opt/data/profiles/*/SOUL.md 2>/dev/null | wc -l
# Should match expected profile count
for p in /opt/data/profiles/*/; do
    sz=$(stat -c%s "$p/SOUL.md" 2>/dev/null || echo 0)
    echo "  $(basename $p): $sz bytes"
done
```

Zero-byte SOUL.md files are stubs (config-only profiles like `default`). Agent profiles (chief-programmer, scout, etc.) should have meaningful content (>500 bytes).

### 3E. Vault integrity

```bash
python3 -c "
import json
d = json.load(open('/opt/data/vault/keys.json'))
print(f'Keys in vault: {len(d.get(\"keys\",{}))}')
for k, v in d.get('keys', {}).items():
    print(f'  {k}: {v.get(\"name\", v.get(\"username\", \"?\"))}')
"
```

### 3F. Cron job health after restart

After a container crash, cron jobs resume on their schedule but may error if they reference scripts that were in a different path structure:

```bash
cat /opt/data/cron/jobs.json | python3 -c "
import sys, json
data = json.load(sys.stdin)
for j in data.get('jobs', []):
    s = j.get('last_status', '?')
    n = j.get('name', j.get('id', '?'))
    sc = j.get('script', '')
    err = j.get('last_error', '')
    if s == 'error':
        print(f'  ❌ {n}')
        print(f'     script={sc} error={err}')
    elif s == 'paused':
        print(f'  ⏸ {n}')
"
```

Common post-crash cron errors:
- `Script not found: /path/to/script.sh` — script path changed or was deleted
- `Broken pipe` — network issue (Wiki Yonote update needs API connectivity)
- `File exists` — lock contention on startup

### 3G. Startup time stamps

When the system started up after the crash, check for cascading restarts:

```bash
cat /opt/data/logs/errors.log | grep -E 'Another gateway instance|Double-running|SIGTERM' | head -10
```

`Another gateway instance (PID X) started during our startup. Exiting to avoid double-running.` — normal when `--replace` and s6-supervise both try to start the gateway simultaneously. The process exits cleanly and the survivor continues.

### 3H. Docker Swarm zombie service detection

When a Swarm service has **invalid volume mounts** (directories that don't exist on the host), it enters an infinite restart loop (every ~5 seconds). This consumes dockerd CPU (35%+) and starves all other containers.

**Symptom:** Host load >30 even though the Hermes container is idle. `ps aux` shows `dockerd` consuming >30% CPU with many child threads.

**Detection from host:**
```bash
ssh root@host "docker service ls --format '{{.Name}} {{.Replicas}} {{.Image}}'"
# Look for services stuck in "0/1" failing state

ssh root@host "docker service ps <name> --no-trunc | tail -5"
# Shows latest attempt with mount error

ssh root@host "journalctl -u docker --since '30 min ago' --no-pager | grep -i 'error\\|fail' | tail -10"
```

**Common error:** `failed to mount local volume: mount /root/<path>: ... no such file or directory`

**Fix:**
```bash
ssh root@host "docker service rm <service_name>"
```

After removal, dockerd CPU drops from 35%+ to normal within 30 seconds.

**Residual Swarm mode check:** Even without services, Swarm mode overhead may keep Docker busy:
```bash
ssh root@host "docker info | grep -i swarm"
# 'Swarm: active' + no services → consider `docker swarm leave --force` on single-node
```

### 3I. Container CPU limits check

No CPU limits = the container can consume all host cores, amplifying any crash scenario:

```bash
cat /sys/fs/cgroup/cpu.max
```

- `max 100000` = **NO LIMIT** — container can use all host cores
- `25000 100000` = 2.5 CPU cores limit

**Fix from host (no restart needed):**
```bash
ssh root@host "docker update --cpus='2.5' --memory='6G' --memory-swap='6G' <container_name>"
```

### 3J. All-files integrity check

After confirming state.db is healthy, also verify all on-disk data survived:

```bash
# Golden Library
ls /opt/data/golden-library/sites/*.md 2>/dev/null | wc -l

# Standards
ls /opt/data/standards/*.md 2>/dev/null | wc -l

# Vault
python3 -c "import json; d=json.load(open('/opt/data/vault/keys.json')); print(f'Vault keys: {len(d.get(\"keys\",{}))}')"

# Agent profiles — non-zero SOUL.md files
for p in /opt/data/profiles/*/; do
    sz=$(stat -c%s \"$p/SOUL.md\" 2>/dev/null || echo 0)
    echo "  $(basename $p): $sz bytes"
done

# Skills on disk
ls /opt/data/skills/*/*/SKILL.md 2>/dev/null | wc -l

# State files
for f in agent_ratings.json feedback_history.json lessons.json; do
    [ -f \"/opt/data/state/$f\" ] && echo \"  $f: $(wc -l < /opt/data/state/$f) lines\" || echo \"  $f: MISSING\"
done

# Playbook
[ -f /opt/data/playbook/rules.json ] && echo \"  playbook/rules.json: $(wc -l < /opt/data/playbook/rules.json) lines\" || echo \"  playbook/rules.json: MISSING\"
```

Zero-byte or missing files after a crash = filesystem corruption or incomplete volume mount.

## Phase 4: Host-side diagnostics (when accessible)

If SSH to the host works:

```bash
ssh -i <key> root@172.17.0.1 "
  echo '=== OOM HISTORY ==='
  dmesg -T | grep -i 'oom\|killed' | tail -10
  echo '=== DOCKER PS ==='
  docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Image}}'
  echo '=== DOCKER INSPECT (hermes container) ==='
  docker inspect hermes --format '{{.State.ExitCode}} {{.State.FinishedAt}} {{.State.OOMKilled}}' 2>/dev/null
  echo '=== HIGH CPU ==='
  ps aux --sort=-%cpu | head -8
  echo '=== DOCKER DAEMON LOGS ==='
  journalctl -u docker --since '24 hours ago' --no-pager | grep -i 'error\|oom\|kill\|fail' | tail -10
"
```

Key host-side signals:
- **dockerd at 35%+ CPU** → Docker daemon misbehaving, can starve containers
- **systemd-udevd at 12% + N clones** → kernel flooding udev events (bad disk, USB loop, or kernel module). See `infrastructure-reconnaissance` skill's pitfalls table for diagnosis steps
- **OOM killer in dmesg** → host was out of memory, Docker killed containers to reclaim RAM
- **Container exit code 137** → SIGKILL from Docker (OOM or resource limit exceeded)

## Quick-reference diagnostic script

Run this inside the Hermes container for a 30-second post-crash assessment:

```bash
# Save as /opt/data/scripts/crash-forensics.sh
echo '=== TIMELINE ==='
cat /opt/data/logs/container-boot.log | grep -E 'started|stopped|registered' | tail -5
echo ''
echo '=== SHUTDOWN DIAG (last) ==='
grep -A10 'loadavg_1m' /opt/data/logs/gateway-shutdown-diag.log | tail -8
echo ''
echo '=== STATE DB ==='
python3 -c "
import sqlite3
c = sqlite3.connect('/opt/data/state.db')
print('Integrity:', c.execute('PRAGMA integrity_check').fetchone()[0])
print('Sessions:', c.execute('SELECT count(*) FROM sessions').fetchone()[0])
print('Messages:', c.execute('SELECT count(*) FROM messages').fetchone()[0])
try:
    print('FTS rows:', c.execute('SELECT count(*) FROM messages_fts_data').fetchone()[0])
except: print('FTS: empty/broken')
c.close()
"
echo ''
echo '=== ERRORS (last crash) ==='
grep 'SIGTERM' /opt/data/logs/errors.log | tail -3
echo ''
echo '=== RECOVERY FILES ==='
ls -la /opt/data/state.db.recovered* 2>/dev/null || echo 'None'
echo ''
echo '=== PROFILES ==='
ls /opt/data/profiles/*/SOUL.md 2>/dev/null | wc -l
```
