# Host Cleanup: Real-World Example (14 GB freed)

**Server:** Ubuntu 22.04, 79 GB disk, Docker-heavy (10+ containers)
**Context:** Hermes Agent running in Docker container, SSH access via ed25519 key
**Before:** 60 GB used (80%) — **After:** 46 GB used (62%) — **Freed: 14 GB**

## Full Step Sequence

All commands run via SSH from the Hermes container:
```bash
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@HOST_IP "<command>"
```

### Step 1: Diagnosis

```bash
df -h
docker system df
du -sh /root/* | sort -rh | head -20
du -sh /root/.hermes/  # 4.3 GB!
find /root -maxdepth 4 -type f -size +10M -exec ls -lh {} \; 2>/dev/null | sort -k5 -rh
journalctl --disk-usage  # 470 MB
dpkg -l 'linux-image-*' | grep '^ii'  # 3 old kernels
```

### Step 2: Docker cleanup (freed ~9 GB)

```bash
# 1. Remove exited container (5.03 GB writable layer!)
docker rm hermes-gateway

# 2. Remove old tagged image (3.6 GB)
docker rmi nousresearch/hermes-agent:v2026.6.19

# 3. Remove dangling <none> images (543 MB)
docker image prune -f
```

### Step 3: State.db copies (freed ~2.4 GB)

```bash
# Multiple copies accumulated from migration + backups:
rm -f /root/.hermes/state.db.new
rm -f /root/.hermes/state.db.backup.v0151
rm -rf /root/hermes-pre-restart-backup/
```

### Step 4: Pre-migration backup (freed 4.3 GB)

```bash
rm -rf /root/.hermes_pre_migration_20260622_191013/
```

### Step 5: Journald logs (freed ~300 MB)

```bash
journalctl --vacuum-size=200M
```

### Step 6: Apt cache (freed 338 MB)

```bash
apt clean -y
```

### Step 7: Old kernels (freed ~1.2 GB)

3 old kernels found (5.15.0-126, 5.15.0-179); current was 5.15.0-181.

```bash
# Identify old kernels
dpkg -l 'linux-image-*' | grep '^ii'
uname -r  # verify current

# Remove old ones + their headers/modules
apt remove --purge -y linux-image-5.15.0-126-generic linux-image-5.15.0-179-generic
apt autoremove --purge -y
```

## Key Lessons

1. **Docker is the biggest hog** — exited containers' writable layers can be 5 GB+. Always check `docker system df` first.
2. **Hermes migration leaves 5+ GB of backup debris** — the `_pre_migration_*` dir + `hermes-pre-restart-backup` + multiple `state.db.*` copies.
3. **Old kernels accumulate silently** — modules + headers + actual image = ~400 MB each.
4. **Use SSH for remote cleanup** — one SSH session per step, or pipe multiple commands. Verify SSH key works before starting.
5. **Log what you did** — write to `/root/cleanup-YYYYMMDD.log` for audit trail.
6. **Safety rules:** Never delete active `state.db`. Never delete running containers. Never remove the current kernel. Never use `docker image prune -a` during active deploys (may remove rollback images).
