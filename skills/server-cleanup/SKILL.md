---
name: server-cleanup
category: devops
description: Clean up /tmp, package caches, language build caches (pip/uv/npm), journald logs, Hermes image caches, and old log files on Linux servers. Container-aware — gracefully skips unavailable subsystems (journalctl, apt).
tags: [cleanup, maintenance, cron, disk-space, system]
trigger: user mentions server cleanup, disk space running low, cron job failed with "script not found", or you notice stale cache files during other work
linked_files:
  - scripts/cleanup.sh: Runnable shell script for automated cleanup (recommended for cron jobs)
  - references/container-env.md: Container-specific quirks (no journalctl, minimal apt, etc.)
  - references/host-cleanup-example.md: Real-world 14GB host cleanup transcript — Docker, state.db, old kernels, pre-migration backup
---

# Server Cleanup / System Maintenance

Run this when disk space is tight, caches are bloated, or as a periodic cron job. Designed for both bare-metal Linux and containerized environments.

## Quick Procedure

```bash
# Are you root or in the hermes user home? Check first:
whoami
echo "$HOME"
```

The canonical cleanup script lives at `scripts/cleanup.sh` inside this skill. To use it as a cron target:

```bash
# One-time setup: copy the script to a stable location
cp "$(skill_view server-cleanup file_path=scripts/cleanup.sh)/scripts/cleanup.sh" /opt/data/scripts/cleanup.sh
chmod +x /opt/data/scripts/cleanup.sh

# Verify the script landed where cron expects it
test -x /opt/data/scripts/cleanup.sh && echo "OK" || echo "MISSING"

# Then run it directly
/opt/data/scripts/cleanup.sh
```

> **Cron setup check:** If your cron job fails with "Script not found: /opt/data/scripts/cleanup.sh", the one-time `cp` step above was never run. Run it now, then schedule via `crontab -e`.
>
> **Cron fallback (no user present):** When the script is missing and you're running unattended (cron job, no user to ask), fall back to running the cleanup steps below directly via terminal(). The steps are ordered highest-gain-first and container-aware — each step gracefully handles missing subsystems (no journalctl, no apt, etc.). Inline execution is slower but fully equivalent to the script.

## Cleanup Steps (in order, highest-gain first)

Priority ordering below frees the most space fastest. Run the full sequence for a thorough clean.

### 0. Prerequisite — estimate total reclaimable space first

```bash
# Docker
docker system df 2>/dev/null | head -5
# Large files in /root
du -sh /root/.hermes/state.db* /root/hermes-pre-restart-backup/ /root/.hermes_pre_migration*/ 2>/dev/null | sort -rh
# Old kernels
dpkg -l 'linux-image-*' 2>/dev/null | grep '^ii' | grep -v "$(uname -r)" || echo "no old kernels"
```

### 1. Docker — remove dead containers, old images, dangling layers

**This is usually the biggest win** (often 5–15 GB reclaimable).

```bash
# Remove exited containers (check first: docker ps -a --filter status=exited)
docker container prune -f 2>/dev/null || true

# Remove old/unused images (check first: docker images)
docker image prune -a -f 2>/dev/null || true  # removes ALL unused images
# OR just dangling: docker image prune -f       # removes <none> layers only

# Remove specific old tagged image
# docker rmi nousresearch/hermes-agent:v2026.6.19

# Remove build cache
docker builder prune -f 2>/dev/null || true
```

See `references/host-cleanup-example.md` for a real transcript showing ~9 GB from Docker alone.

### 2. State.db backup copies — old .new, .backup, pre-restart backups

Hermes migrations and restarts leave behind multiple 300MB+ copies of state.db.

```bash
# Safety: NEVER delete the active state.db
ls -lh "$HOME/.hermes/state.db"  # confirm this is the current one

# Delete safe copies (all safe to remove if state.db is current):
rm -f "$HOME/.hermes/state.db.new" 2>/dev/null || true
rm -f "$HOME/.hermes/state.db.backup"* 2>/dev/null || true
rm -rf "$HOME/hermes-pre-restart-backup/" 2>/dev/null || true
```

### 3. Pre-migration backup directories

After a successful Hermes migration, the pre-migration snapshot can be 5GB+.

```bash
# Check it exists:
ls -d "$HOME/.hermes_pre_migration"* 2>/dev/null || echo "none"

# Only delete if migration was successful and you don't need rollback:
# rm -rf "$HOME/.hermes_pre_migration_"* 2>/dev/null || true
```

### 4. Old kernels (Ubuntu/Debian hosts)

Each old kernel + modules + headers is ~400MB. Keep the current + one backup.

```bash
current_kernel=$(uname -r)
dpkg -l 'linux-image-*' 2>/dev/null | grep '^ii' | awk '{print $2}' | grep -v "$current_kernel" || echo "no old kernels"

# Remove old ones:
# apt remove --purge -y linux-image-OLDVERSION linux-headers-OLDVERSION 2>/dev/null || true
# apt autoremove --purge -y 2>/dev/null || true  # cleans leftover modules/tools
```

### 5. /tmp — stale files
```bash
# Primary: files not accessed in 1 day
find /tmp -type f -atime +1 -delete 2>/dev/null
# Secondary: files with anomalously old mtime (e.g. unpacked archives with
# timestamps set to 1985, stale build artifacts).  -atime misses these when
# diagnostic commands (du, ls, stat) recently bumped the access time.
find /tmp -type f -mtime +60 -delete 2>/dev/null
find /tmp -type d -empty -delete 2>/dev/null
```

**Known large /tmp items on container hosts:**
- `fastembed_cache` (241 MB+) — ML embedding cache, actively used by Hermes. Keep unless >7 days stale.
- `icon-download` — temp icon staging during icon-sourcing tasks. Cleaned by mtime pass after 60 days.
- `tirith-install-*` — tool installer leftovers. <7 days, keep.

### 6. Package manager caches
```bash
apt-get clean 2>/dev/null          # Debian/Ubuntu
dnf clean all 2>/dev/null          # Fedora/RHEL
yum clean all 2>/dev/null          # CentOS 7
apk cache clean 2>/dev/null        # Alpine
```

### 7. Language/build caches
```bash
# pip — if installed
pip cache purge 2>/dev/null || pip3 cache purge 2>/dev/null || true

# uv — if installed (can reach 10+ GB silently)
# Find uv first — can be in /usr/local/bin, ~/.local/bin, or /root/.local/bin
which uv 2>/dev/null || /usr/local/bin/uv --version 2>/dev/null || ~/.local/bin/uv --version 2>/dev/null || echo "uv not found"
# Check cache size before cleanup for accurate freed-space reporting
uv cache dir 2>/dev/null && du -sh "$(uv cache dir 2>/dev/null)" 2>/dev/null || true
# Clean the cache
uv cache clean 2>/dev/null || true
# Nuclear option for extreme cases: rm -rf ~/.cache/uv/*

# npm / pnpm / yarn (npm cache can reach 1+ GB)
npm cache clean --force 2>/dev/null || true
pnpm store prune 2>/dev/null || true
yarn cache clean 2>/dev/null || true
rm -rf ~/.npm/_prebuilds ~/.npm/_npx 2>/dev/null || true

# node-gyp cache (often ~65MB)
rm -rf ~/.cache/node-gyp/* 2>/dev/null || true

# Playwright browser binaries (600MB+ for chromium + ffmpeg)
# Only safe if you don't use Playwright for testing on this machine
rm -rf ~/.cache/ms-playwright/* 2>/dev/null || true

# HuggingFace model cache (200MB+)
# Only remove if models aren't needed: rm -rf ~/.cache/huggingface/* 2>/dev/null || true
```

### 7b. Old development artifacts (host-only)
```bash
# .hermes.bak — leftover from migration (500MB+)
rm -rf ~/.hermes.bak 2>/dev/null || true

# Cursor/VSCode server — not needed on production server (700MB+)
rm -rf ~/.cursor-server 2>/dev/null || true

# Old orphan Docker images (0 containers):
# docker images | while read repo tag id rest; do
#   [ "$(docker ps -a --filter ancestor=$id -q | wc -l)" -eq 0 ] \
#     && echo "$repo:$tag ($id)" && docker rmi "$id" 2>/dev/null
# done
```

### 8. Journald logs (non-container)
```bash
journalctl --disk-usage 2>/dev/null && journalctl --vacuum-time=3d 2>/dev/null
```

### 9. Hermes image caches and data caches

Cache and image_cache dirs may live at the Hermes data root level (e.g. `/opt/data/`) rather than under `$HOME` (e.g. `/opt/data/home/`). Check BOTH locations:

```bash
# Check under $HOME
find "$HOME/image_cache" "$HOME/cache" -type f -mtime +7 -delete 2>/dev/null
find "$HOME/image_cache" "$HOME/cache" -type d -empty -delete 2>/dev/null

# Also check at Hermes data root (parent of $HOME) — common in container setups
hermes_root=$(dirname "$HOME")
if [ "$hermes_root" != "/" ] && [ -d "$hermes_root/image_cache" ] || [ -d "$hermes_root/cache" ]; then
  find "$hermes_root/image_cache" "$hermes_root/cache" -type f -mtime +7 -delete 2>/dev/null
  find "$hermes_root/image_cache" "$hermes_root/cache" -type d -empty -delete 2>/dev/null
fi

# Also check other profiles
find "$HOME/profiles" -maxdepth 3 \( -name image_cache -o -name cache \) -type d \
  -exec sh -c 'find "$1" -type f -mtime +7 -delete; find "$1" -type d -empty -delete' _ {} \; 2>/dev/null
```

### 10. Old logs under $HOME
```bash
find "$HOME" -maxdepth 3 -name "*.log" -mtime +14 -delete 2>/dev/null
```

### 11. Stale AI coding tool artifacts — Codex/Claude Code and LSP servers

Coding AI assistants (Claude Code / Codex) and their LSP (Language Server Protocol) processes can silently consume significant memory and disk even when not actively used.

**Memory hogs (check with `ps aux`):**
- `tsserver.js` (TypeScript Language Server) — 150-200 MB each, often 2-3 processes (~400 MB total)
- `typescript-language-server` — 50-70 MB
- Node-based LSP for Python (pyright), PHP (intelephense), YAML, Bash — each 50-100 MB when running

**Disk hogs (check with `du -sh`):**
- `~/.codex/` — Claude Code home directory, 80-90 MB (sessions, logs, configs, SQLite databases)
- `lsp/` — Language server packages (typescript, pyright, intelephense, etc.), 240-250 MB

**How to detect:**
```bash
# Running LSP processes
ps aux | grep -E 'tsserver|typescript-language-server|pyright-langserver|intelephense' | grep -v grep

# Codex directory
du -sh ~/.codex/ 2>/dev/null || echo "no .codex"

# LSP installation
du -sh /opt/data/lsp/ 2>/dev/null || echo "no lsp/"
```

**Cleanup:**
```bash
# Kill all LSP processes
pkill -f tsserver 2>/dev/null || true
pkill -f typescript-language-server 2>/dev/null || true
pkill -f pyright-langserver 2>/dev/null || true
pkill -f intelephense 2>/dev/null || true

# Remove Codex completely (only if user confirms they don't use it)
rm -rf ~/.codex/ 2>/dev/null || true

# Remove LSP packages
rm -rf /opt/data/lsp/ 2>/dev/null || true
```

**⚠️ Check with user first:** Codex/Claude Code is a tool the user may use actively. Always ask before removing. The LSP servers auto-start when Codex opens a project and may linger after the session ends.

## Pitfalls

- **`-atime +1` can miss stale files** when diagnostic commands (du, ls, stat) bump the access time. The cleanup script now runs a secondary `-mtime +60` pass. If /tmp is still large after cleanup, check atime vs mtime.
- **`fastembed_cache` in /tmp (241 MB+)** — actively used ML embedding cache. Do NOT delete aggressively; only files >60 days old via the mtime secondary pass.
- **journalctl missing** → You're in a container. Skip step 8 gracefully (no error).
- **pip missing** → PEP 668 environment; use `pip3` or `uv` instead. Skip gracefully.
- **apt-get clean fails** → Possibly no apt (Alpine: `apk cache clean`). Try the distro-appropriate command.
- **Never delete files modified in the last 24h** from cache dirs — they may be in active use by a running agent or build.
- **`atime +1` in /tmp** is preferred over `mtime` because files can be created old (unpacked archives). Use `atime` or `mtime` depending on context.
- **node-compile-cache in /tmp owned by root** — If /tmp/node-compile-cache exists with root-owned files, rm -rf will fail with Permission denied for the hermes user. Only root (or container host) can clean it. On a managed host, skip it (5-6 MB is negligible) or escalate.
- **Check disk before/after** to confirm actual savings:
  ```bash
  df -h / | tail -1
  ```
- **Docker: never prune with `-a` if you're mid-deploy** — it removes images not referenced by running containers, which may include the previous version of your app image that a rollback would need. Prefer `docker image prune -f` (dangling only) unless you've verified.
- **State.db: NEVER remove the active state.db** — only remove `.new`, `.backup*`, and pre-restart directories. The active file is `state.db` (no suffix).
- **Old kernels: never remove the currently running kernel** — check with `uname -r` first. Leave at least one older kernel as fallback in case the new one fails to boot.
- **SSH remote cleanup: verify SSH access before running destructive commands** — a broken SSH session mid-cleanup is worse than not cleaning at all.
- **Cache dirs may live outside $HOME** — Hermes data directories (`image_cache`, `cache`) often sit at the environment root (e.g. `/opt/data/`) while `$HOME` is a subdirectory (e.g. `/opt/data/home/`). Step 9 now checks both locations via `dirname "$HOME"`, but always verify with `find /opt/data -maxdepth 2 -type d \( -name image_cache -o -name cache \)` before assuming they're under `$HOME`.

## Remote Host Cleanup (via SSH)

When the target is a remote host (not the local container):

```bash
# 1. Check current state
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "df -h && docker system df"

# 2. Run cleanup steps remotely (each as a separate SSH call)
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "docker container prune -f"
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "docker image prune -f"
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "apt clean -y"
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "journalctl --vacuum-size=200M"
# ... etc

# 3. Verify final state
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "df -h"
```

Or run the whole cleanup as a script on the remote host:
```bash
# Copy the script
scp -i ~/.ssh/id_ed25519 /opt/data/skills/server-cleanup/scripts/cleanup.sh root@HOST_IP:/tmp/
# Execute remotely
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "bash /tmp/cleanup.sh"
# Clean up the script
ssh -i ~/.ssh/id_ed25519 root@HOST_IP "rm /tmp/cleanup.sh"
```

## Verification

After cleanup, report:
- /tmp size
- apt cache size (if available)
- journalctl disk usage (if available)
- image_cache + cache sizes
- Total freed space (or "already clean")

If all caches are < 1 MiB, report "System already clean — nothing to free."
