---
name: server-cleanup
description: Automated server disk cleanup — /tmp, caches, logs, journals, apt. Use when running maintenance, low-disk remediation, or setting up a cleanup cron job.
tags: [server, cleanup, disk, maintenance, cron]
triggers:
  - "server cleanup"
  - "disk cleanup"
  - "очистка сервера"
  - "уборка сервера"
  - "server maintenance"
  - "low disk space"
  - "cleanup cron"
---

# Server Cleanup

Automated disk cleanup for Linux servers and Hermes containers. Run this when disk usage is high or as a scheduled cron job.

## Checklist

Run these in parallel where possible. From inside a container, skip Docker/image layers (host responsibility).

### 1. /tmp
```bash
sudo find /tmp -type f -atime +1 -delete
sudo find /tmp -type d -empty -delete
```

### 2. Package Manager Caches
```bash
uv cache clean
pip cache purge 2>/dev/null || true
npm cache clean --force 2>/dev/null || true
yarn cache clean 2>/dev/null || true
```

### 3. systemd Journals
```bash
sudo journalctl --vacuum-time=3d --vacuum-size=500M
```

### 4. APT
```bash
sudo apt-get clean
sudo apt-get autoremove --purge -y
```

### 5. Image / Cache Directories (files older than 7 days)
```bash
# Find all cache dirs first
find /opt/data /root /home -maxdepth 4 -type d \( -name "image_cache" -o -name "cache" -o -name ".cache" \) 2>/dev/null

# Clean each — use before/after du to report savings
for d in <list>; do
  find "$d" -type f -mtime +7 -delete
  find "$d" -type d -empty -delete
done
```

### 6. Log Rotation
```bash
# Remove rotated logs older than 3 days
find /opt/data/logs -name "*.log.*" -mtime +3 -delete

# Truncate oversized logs (>10M) to last 5000 lines
for f in /opt/data/logs/*.log; do
  SIZE=$(stat -c%s "$f" 2>/dev/null || echo 0)
  if [ "$SIZE" -gt 10485760 ]; then
    tail -5000 "$f" > "${f}.tmp" && mv "${f}.tmp" "$f"
  fi
done
```

### 7. Final Report
Always end with `df -h /` to show before/after state.

## Pitfalls

- **Docker overlay from inside container**: `df` may show 70%+ usage that you cannot reduce from inside the container. Docker image/volume layers belong to the host. Just report it and move on.
- **`find -mtime +N` is wall-clock days**: `-mtime +3` means "modified more than 3×24h ago", not "3 calendar days ago". Use `-mtime +7` for "older than a week".
- **Cached data is not Docker layers**: The user's `/opt/data` typically holds profiles, LSP, git repos — maybe 1-2 GB total. The rest is Docker.
- **apt autoremove —purge -y**: The `--purge` flag removes config files too; always pair with `-y` in cron context.

## References
- `references/cleanup-commands.md` — exact commands with sizing output, ready to copy-paste.
