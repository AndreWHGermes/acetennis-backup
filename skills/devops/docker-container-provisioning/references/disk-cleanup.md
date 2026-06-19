# Server & Docker Disk Cleanup

Systematic disk analysis and safe cleanup — for Hermes containers and host.

## Core Principle

**Analyze first, present list, delete with verification.** Never delete without showing the user what will be removed. Always check `df -h` after major deletions to confirm space was actually freed.

## Analysis Commands

### Inside Container

```bash
# Top-level directories
du -sh /opt/data/*/ | sort -rh | head -20

# Large files >10MB
find /opt/data -type f -size +10M -exec ls -lh {} \; | awk '{print $5, $NF}' | sort -rh | head -25

# Hidden dirs in home (pip/npm/gradle caches)
du -sh /opt/data/home/.* 2>/dev/null | sort -rh | head -10

# Specific cache dirs
du -sh /opt/data/home/.pub-cache /opt/data/home/.dartServer /opt/data/home/.local
```

### On Host (Docker)

```bash
# Docker disk overview
docker system df

# All images with sizes
docker images --format '{{.Size}}\t{{.Repository}}:{{.Tag}}' | sort -rh

# Overlay2 (main Docker storage — can be 40+ GB)
du -sh /var/lib/docker/overlay2/

# Container logs (can be hundreds of MB)
docker ps -a --format '{{.Names}} {{.Size}}'

# Find Docker compose files
find /root -name 'docker-compose*.yml' 2>/dev/null
```

## Safe Deletion Workflow

1. **Show user the list** — with sizes and descriptions of what each item is
2. **Wait for explicit approval** — user may want to keep some projects
3. **Delete in stages** — small deletions first, check `df -h` after each major one
4. **Never delete active containers** — `docker ps` shows what's running
5. **Verify** — `df -h` after cleanup to confirm space reclaimed

## Docker Cleanup (Safe Commands)

```bash
# Remove unused images (safe — only dangling/unused)
docker image prune -f

# Remove stopped containers
docker container prune -f

# Remove unused volumes (CAREFUL — may delete data)
docker volume prune -f

# Remove ALL unused (images + containers + networks + volumes)
docker system prune -f
```

## Common Disk Hogs

| Source | Typical Size | Cleanup |
|--------|-------------|---------|
| Docker overlay2 | 40+ GB | Can't delete active layers; prune unused images |
| Flutter/Dart caches | 500-600 MB | `home/.pub-cache`, `home/.dartServer` |
| Gradle cache | 200+ MB | `.gradle/caches/` |
| node_modules | 50-100 MB each | Delete if project inactive; restore with `npm install` |
| Python venvs | 50-100 MB each | Delete if project inactive |
| Cron output logs | 20-50 MB | `find crons/output/ -type f -mtime +7 -delete` |
| Old APKs/ZIPs | 20-100 MB each | Delete if obsolete |
| Duplicate models | 50-60 MB | Check for Piper/Vosk models copied to multiple dirs |
| state.db | 100-200 MB | Hermes session DB — grows over time, can't delete |

## Pitfalls

- **`df -h` inside container shows overlay, not host disk** — the overlay FS may show different usage than host. Always check host disk too via SSH.
- **Deleting from inside container doesn't always free host space** — overlay FS may not release blocks immediately. Docker pruning on host is more effective.
- **Docker `overlay2` is 40+ GB but active** — most of this is running containers' layers. You can't shrink it without rebuilding images. Focus on pruning unused images/containers.
- **User's key concern: don't break working Hermes** — always verify which containers are active before deleting anything. `docker ps` is your friend.
- **Verify disk space after each major deletion** — `df -h /` inside container AND on host via SSH. If space didn't change, the deletion may have been on a different layer.
