---
name: server-cleanup
category: devops
description: Clean up /tmp, package caches, language build caches (pip/uv/npm), journald logs, Hermes image caches, and old log files on Linux servers. Container-aware — gracefully skips unavailable subsystems (journalctl, apt).
tags: [cleanup, maintenance, cron, disk-space, system]
trigger: user mentions server cleanup, disk space running low, cron job failed with "script not found", or you notice stale cache files during other work
linked_files:
  - references/container-env.md: Container-specific quirks (no journalctl, minimal apt, etc.)
  - references/host-cleanup-example.md: Real-world 14GB host cleanup transcript — Docker, state.db, old kernels, pre-migration backup
  - references/git-bloat-state-db.md: Git bloat from daily state.db commits — why GC doesn't help, history rewrite, .gitignore strategy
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

### 2. State.db repair garbage + backup copies

Hermes state.db repair process leaves behind ~1.7 GB of garbage files.
Also, migrations and restarts leave backup copies.

**Common garbage files (can appear after repair/vacuum corruption recovery):**

| Файл | Размер | Когда появляется |
|------|--------|-----------------|
| `state.db.corrupt.*` | ~560 MB | После обнаружения коррупции БД |
| `state.db.repair_bak` | ~560 MB | Бэкап перед repair (root-owner) |
| `state.db.vac_bak-wal` | ~560 MB | WAL-лог vacuum backup |
| `state.db.vac_bak-shm` | ~1 MB | Shared memory vacuum backup |
| `state.db.recovered` | ~0 bytes | Флаг-маркер восстановления |
| `state.db.new` | varies | После миграции (если миграция не удалила) |
| `state.db.backup.*` | varies | Ручные бэкапы |

**Все эти файлы БЕЗОПАСНО удалять — активный `state.db` всегда без суффикса.**

```bash
# Safety: NEVER delete the active state.db ("/opt/data/state.db" без суффикса)
ls -lh /opt/data/state.db  # confirm this is the active one

# Delete repair garbage:
rm -f /opt/data/state.db.corrupt.* 2>/dev/null || true
rm -f /opt/data/state.db.repair_bak 2>/dev/null || true
rm -f /opt/data/state.db.vac_bak-* 2>/dev/null || true
rm -f /opt/data/state.db.recovered* 2>/dev/null || true

# Delete safe copies:
rm -f /opt/data/state.db.new 2>/dev/null || true
rm -f /opt/data/state.db.backup* 2>/dev/null || true
rm -rf /opt/data/hermes-pre-restart-backup/ 2>/dev/null || true
```

### 2b. Old daily cron backups — state.db + configs-golden

Keeper cron generates daily `state.db.YYYYMMDD_HHMMSS` backups (grows to 30–193 MB each) and `configs-golden-*.tar.gz` (49 MB each) in `/opt/data/backups/`. Left unchecked, this single directory can reach 800+ MB.

**Strategy — keep only the 2 most recent of each type:**

```bash
backup_dir="/opt/data/backups"

# Keep last 2 state.db backups
ls -1t "$backup_dir"/state.db.* 2>/dev/null | tail -n +3 | xargs rm -f

# Keep last 2 configs-golden backups
ls -1t "$backup_dir"/configs-golden-*.tar.gz 2>/dev/null | tail -n +3 | xargs rm -f
```

The `cleanup.sh` script now does this automatically via `cleanup_old_backups()`.

**Pitfall:** The `business_machine_*.sql.gz` backups (314 bytes each, empty) should also be cleaned when they're proven empty (header-only). Check their size: if < 1 KB, they're useless — delete them.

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

### 7b. RAG/ChromaDB venv — CUDA libraries on CPU-only servers (up to 3.4 GB)

**This is the single biggest hidden waste in Hermes deployments on CPU-only servers.** The RAG virtual environment installs `nvidia/` (2.7 GB) + `triton/` (689 MB) + `cuda/` (27 MB) GPU libraries that are completely unused when there is no GPU (`torch.cuda.is_available() = False`). ChromaDB works fine on CPU without them.

**Detection:**
```bash
# Check if we have GPU
python3 -c "import torch; print('CUDA:', torch.cuda.is_available())" 2>/dev/null || echo "torch not available"
# Check how much GPU garbage is installed
test -d /opt/data/rag/.venv && du -sh /opt/data/rag/.venv/lib/python3.13/site-packages/nvidia /opt/data/rag/.venv/lib/python3.13/site-packages/triton 2>/dev/null
```

**Cleanup (CPU-only servers, ~3.4 GB freed):**

**Method A — quick patch (rm -rf site-packages):**
```bash
cd /opt/data/rag
# Backup current working venv
cp -r .venv .venv-gpu-backup
# Remove GPU packages from site-packages
rm -rf .venv/lib/python3.13/site-packages/nvidia
rm -rf .venv/lib/python3.13/site-packages/triton
rm -rf .venv/lib/python3.13/site-packages/cuda*
# Verify RAG still works
python3 -c "import chromadb; print('OK')" 2>/dev/null || { echo "FAILED - restoring backup"; rm -rf .venv; mv .venv-gpu-backup .venv; }
echo "GPU packages removed, RAG working"
```

**Method B — full recreate (cleaner, recommended):**
```bash
cd /opt/data/rag
# Save the DB and server code (they're outside .venv, safe)
# Recreate venv from scratch — uv won't pull GPU deps
uv venv --clear .venv
uv pip install --python .venv/bin/python chromadb fastembed
# Verify
.venv/bin/python -c "import chromadb; print('OK')"
# Also warm up the embedding model
.venv/bin/python -c "from fastembed import TextEmbedding; TextEmbedding(model_name='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')"
```

Method B is better because it produces a clean dependency tree — no stale packages, no version conflicts. The old venv had GPU deps because the original install pulled them transitively; a fresh `uv pip install chromadb fastembed` correctly skips them.

**Pitfall:** `nvidia` package names vary across RAG setup scripts. Check also for: `nvidia-*`, `cuda-*`, `triton-*`. Only do this if confirmed `torch.cuda.is_available() = False`.

### 7c. `node_modules` sprawl — multiple copies across project dirs (up to 1 GB)

Hermes and related tooling install multiple independent `node_modules` trees. Each is ~100-500 MB.

**Common locations and typical sizes:**
| Location | Typical size | Notes |
|----------|-------------|-------|
| `/opt/hermes/node_modules` | 503 MB | Hermes core, do NOT remove |
| `/opt/data/admin/node_modules` | 326 MB | GrapesJS admin panel, not always in use |
| `/opt/data/lsp/node_modules` | 243 MB | Language servers (intelephense, pyright, typescript) |
| `/opt/data/yonote-dist/node_modules` | 100 MB | Yonote client |

**How to find:** `find /opt/data /opt/hermes -maxdepth 4 -name node_modules -type d 2>/dev/null | while read d; do du -sh "$d" 2>/dev/null; done | sort -rh`

**Before removing any non-core node_modules, confirm with user.**

**Optimisation — built frontends (dist/ exists) can lose node_modules:**

If a frontend project has a `dist/` directory already built and served, its `node_modules/` is only needed for re-building. Reclaim safely:

```bash
# Check: if dist/ exists with real content, node_modules is optional
for d in /opt/data/*/node_modules; do
  dir=$(dirname "$d")
  if [ -d "$dir/dist" ] && [ "$(ls -A "$dir/dist" 2>/dev/null)" ]; then
    echo "Built dist/ found: du -sh \"$d\""
  fi
done

# Actual cleanup (only after confirming with user):
# rm -rf /opt/data/bormostats/frontend/node_modules  # dist/ exists, can be reinstalled via npm ci
# rm -rf /opt/data/grapesjs-demo/node_modules         # likely not actively developed
```

**Real-world finds:**
- `bormostats/frontend/node_modules` (195 MB) — React + Vite, `dist/` is only 1 KB (small index.html + assets). Frontend likely needs rebuilds, so keep unless workflow uses prebuilt.
- `grapesjs-demo/node_modules` (55 MB) — Demo project, not actively developed.
- `tools/node_modules` (142 MB) — Only depends on `@openai/codex` (deprecated CLI). No active process uses it.

### 7d. Old development artifacts (host-only)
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

### 7e. Massive unused statically-linked binaries in `.local/bin/` (700 MB+)

Statically-linked binaries downloaded for one-off tasks (ClickHouse, old kubectl versions, etc.) silently consume hundreds of MB in `~/.local/bin/` long after they're last used. **This is the #1 silent space hog on Hermes container setups.**

**Detection:**
```bash
# Find large binaries (50 MB+)
find "$HOME/.local/bin" -type f -size +50M -ls 2>/dev/null
find /opt/data/home/.local/bin -type f -size +50M -ls 2>/dev/null

# Check if they're actually running
for bin in $(find "$HOME/.local/bin" -type f -size +50M 2>/dev/null | head -5); do
  name=$(basename "$bin")
  pgrep -x "$name" >/dev/null 2>&1 && echo "$name: RUNNING" || echo "$name: NOT RUNNING"
done
```

**Real-world find:** `clickhouse` binary — 695 MB sitting in `/opt/data/home/.local/bin/`, never used, no ClickHouse process running. It was downloaded for a test and forgotten.

**Cleanup (only for confirmed-not-running binaries):**
```bash
# List candidates first
ls -lh "$HOME/.local/bin" 2>/dev/null
# Remove only after confirming the binary is not in use
# rm -f "$HOME/.local/bin/clickhouse"  # example
```

**Pitfall:** Only remove ~/.local/bin/ binaries you can positively identify as unused. Some binaries are needed by cron jobs or other services (e.g. cloudflared at 39 MB may be intentional). The safe pattern is: verify no process is running → ask user → delete.

### 7h. Git repository bloat — daily-backup repos (500 MB+)

When git is used for daily backups (git add -A + git commit), the `.git` directory grows quickly — every daily commit snapshots the entire working tree. Large tracked files (state.db at 193 MB, configs-golden at 49 MB) compound this. A repo that's only 30 days old can already hit 675 MB.

**Detection:**
```bash
# Check git size
git -C /opt/data count-objects -vH 2>/dev/null
du -sh /opt/data/.git 2>/dev/null

# Find largest objects in pack files
git -C /opt/data verify-pack -v .git/objects/pack/pack-*.idx 2>/dev/null | sort -k3 -rn | head -10

# Largest blobs by name
git -C /opt/data rev-list --objects --all 2>/dev/null | \
  git -C /opt/data cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' 2>/dev/null | \
  grep '^blob' | sort -k3 -rn | head -10
```

**Cleanup options (in order of aggression):**

**A) Git GC (gentle, may not reclaim space from large committed files):**
```bash
# ⚠️ On a 500+ MB .git repo, this can take 2-5 minutes.
# Use terminal(timeout=300) explicitly to avoid timeout.
git -C /opt/data gc --aggressive --prune=now
```

> **⚠️ When GC won't help:** If the bloat comes from large committed files (state.db snapshots at 193 MB each), `gc --aggressive` consolidates loose objects but does **not** remove the committed data. A 689 MB .git inspected after GC was still 694 MB (slightly grew from temp files). See `references/git-bloat-state-db.md` for analysis and more aggressive options (history rewrite, switching backup strategy).

**B) Rewrite history to keep only last N days (destructive, irreversible):**
```bash
# Keep only last 7 days of snapshots; rewrites all SHAs
git -C /opt/data checkout --orphan temp main
git -C /opt/data commit -m "Squashed: clean history from $(date +%Y-%m-%d)"
git -C /opt/data branch -D main
git -C /opt/data branch -m main
git -C /opt/data reflog expire --expire=now --all
git -C /opt/data gc --aggressive --prune=now
```

**C) Stop using git for daily backups entirely (for very large state.db files):**
State.db grows by ~30 MB/day. A monthly git history will reach 1+ GB. Consider switching to rotating file-based backups (keep last 2 copies) instead of git.

**Real-world find:** `/opt/data/.git` at 675 MB after 10 daily backups (June 28 → July 7). Largest objects are state.db snapshots (~193 MB each) and configs-golden archives (~49 MB each) committed daily. A simple `git gc` freed ~200 MB.

**Pitfall:** `git gc --aggressive` is CPU-intensive on large repos (can take 30-60 seconds). Don't run during peak load. Option B rewrites ALL SHAs — anyone with a clone will need a fresh fetch.

### 7f. Profile logs directories (120 MB+)

Each Hermes agent profile may accumulate logs at `profiles/<name>/logs/`. These are outside the standard `$HOME/*.log` scan range (step 10), and the cleanup script's `-maxdepth 3` from `$HOME` doesn't reach them at `$ROOT_DIR/profiles/`.

**Detection:**
```bash
find "$ROOT_DIR/profiles" -maxdepth 3 -type d -name logs -exec du -sh {} \; 2>/dev/null | sort -rh
```

**Cleanup (remove logs older than 14 days):**
```bash
find "$ROOT_DIR/profiles" -maxdepth 4 -type d -name logs -exec sh -c 'find "$1" -type f -mtime +14 -delete' _ {} \; 2>/dev/null
```

Pitfall: Some profiles store critical operational data alongside logs. Only delete files matching `*.log` or files in a `logs/` subdirectory — never touch other dirs.

### 7g. Stale one-off Python virtual environments (300 MB+)

Python environments created for one-off analysis tasks (trends, playwright, pytrends, etc.) silently consume 100–170 MB each and are never cleaned up. Unlike active service venvs (lifeos, rag, bormostats), these are standalone — no cron job or process references them.

**Detection:**
```bash
# Find all venvs and their last-modified date
find /opt/data -maxdepth 3 -type d \( -name ".venv" -o -name "venv" -o -name "env" -o -name ".btn-venv" -o -name "*_venv" \) \
  -exec sh -c 'echo "$(du -sh "$1" 2>/dev/null | cut -f1)\t$(stat -c "%y" "$1/bin/python3" 2>/dev/null | cut -d. -f1)\t$1"' _ {} \; 2>/dev/null | sort -rh

# Check if anything references them (scripts, cron)
for v in /opt/data/trends_venv /opt/data/.btn-venv /opt/data/marketplace/.venv; do
  [ -d "$v" ] || continue
  refs=$(grep -rl "$(basename "$v")" /opt/data/scripts/ /opt/data/cron/ 2>/dev/null | wc -l)
  echo "$v: $refs references"
done
```

**Real-world finds:**
- `trends_venv` (171 MB) — Google Trends analysis, pytrends + pandas + numpy + lxml. No cron or service references it.
- `.btn-venv` (138 MB) — Playwright browser automation, only has playwright + greenlet + pyee. No references, stale since creation.

**Cleanup (only after confirming no cron/process references):**
```bash
# For a dead one-off venv
rm -rf /opt/data/trends_venv /opt/data/.btn-venv
```

**Pitfall:** Never remove `.venv` dirs of actively running services (lifeos, rag, bormostats) — their systemd/tmux/cron jobs depend on them. Cross-reference with `ps aux` and cron jobs before deleting. The one-off pattern is: the venv was created by hand for `pip install <analysis-tool>`, used once, never touched again.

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
- **State.db: NEVER remove the active state.db** — only remove `.corrupt.*`, `.repair_bak`, `.vac_bak-*`, `.new`, `.backup*`, and pre-restart directories. The active file is `state.db` (no suffix). The repair process can leave up to 1.7 GB of garbage in ONE corruption event (corrupt + repair_bak + vac_bak-wal + vac_bak-shm). Check ALL `.corrupt.*`, `.repair_bak`, `.vac_bak-*` files — they're safe to delete but easy to miss.
- **Old kernels: never remove the currently running kernel** — check with `uname -r` first. Leave at least one older kernel as fallback in case the new one fails to boot.
- **SSH remote cleanup: verify SSH access before running destructive commands** — a broken SSH session mid-cleanup is worse than not cleaning at all.
- **Cache dirs may live outside $HOME** — Hermes data directories (`image_cache`, `cache`) often sit at the environment root (e.g. `/opt/data/`) while `$HOME` is a subdirectory (e.g. `/opt/data/home/`). The cleanup script now checks both locations (HOME and ROOT = `dirname $HOME`), but always verify with `find /opt/data -maxdepth 2 -type d ( -name image_cache -o -name cache )` before assuming they're under `$HOME`.
- **Installed script gets stale after skill patches** — The cron job runs `/opt/data/scripts/cleanup.sh` (a one-time copy from the skill). After patching the skill's `scripts/cleanup.sh`, re-copy to the installed location:
  ```bash
  cp "$(skill_view server-cleanup file_path=scripts/cleanup.sh)/scripts/cleanup.sh" /opt/data/scripts/cleanup.sh
  ```
- **Root-level .cache may hold stale uv cache** — `uv cache clean` only cleans the cache dir that `uv cache dir` points to. In container setups with `$HOME` at a subdirectory, there may be a second uv cache at `/opt/data/.cache/uv` from an older uv invocation. The script now cleans that too via `rm -rf`. If you see "425M" uv cache after running the script, check `ls -la /opt/data/.cache/uv`.

## Finding & Cleaning Project-Specific Containers on Docker Host

**Key insight:** In a containerized Hermes setup, project Docker containers often live on the **HOST** (accessed via `docker exec` from within the Hermes container), not inside the Hermes container itself. These containers consume disk space on the host even when the project is no longer active.

**How to find them:**
```bash
# SSH to host
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker ps -a --format '{{.Names}}  {{.Size}}  {{.Status}}' | grep PROJECT"
# Or list all and filter manually
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "docker ps -a --format 'table {{.Names}}\t{{.Size}}\t{{.Status}}'"
```

**Cleanup sequence for a dead project:**
```bash
# Stop and remove containers
docker stop $(docker ps -aq --filter name=PROJECT)
docker rm $(docker ps -aq --filter name=PROJECT)
# Remove images
docker rmi $(docker images --format "{{.Repository}}:{{.Tag}}" | grep PROJECT)
# Remove host data dirs
rm -rf /root/PROJECT*
# Prune dangling layers
docker image prune -f
docker builder prune -f
# Clean Caddy config if applicable
sed -i "/PROJECT/d" /etc/caddy/Caddyfile
caddy reload --config /etc/caddy/Caddyfile
```

**Pitfall:** Even stopped containers consume disk (virtual sizes). `docker ps -a` shows ALL containers including stopped ones. Always use `-a` when checking—`docker ps` (without `-a`) only shows running containers and hides the disk hogs.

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

## Auto-cleanup via cron + Python script (Hermes-ecosystem only)

After a manual cleanup, set up automatic daily cleanup to prevent gradual re-filling. Only works within Hermes (uses Hermes cron, state.db logic, etc.).

**Python script:** `/opt/data/tools/cleanup.py` — covers state.db garbage, old backups, caches, screenshots, /tmp agent-browser dirs, and host Docker prune.

**Cron setup:**
```bash
ln -sf /opt/data/tools/cleanup.py /opt/data/home/.hermes/scripts/cleanup.py
cronjob action=create name=auto-cleanup schedule="0 4 * * *" script=cleanup.py no_agent=true deliver=local
```

**What the script cleans daily at 4:00 AM:**
1. State.db garbage (`.corrupt.*`, `.repair_bak`, `.vac_bak-*`)
2. Old backups (older than 3 days, keeps last 3)
3. Browser screenshots cache (`/opt/data/cache/screenshots/`)
4. pip cache, uv cache, huggingface cache (`~/.cache/`)
5. `/tmp/fastembed_cache`
6. Stale `/tmp/agent-browser-*` leftover directories
7. Docker image prune + builder prune on host (via SSH, best-effort)

**Pitfall:** The script's cron symlink points to `/opt/data/home/.hermes/scripts/cleanup.py`. If the Hermes home directory is recreated, the symlink breaks — re-run the `ln -sf` command.

## Verification

After cleanup, report:
- /tmp size
- apt cache size (if available)
- journalctl disk usage (if available)
- image_cache + cache sizes
- Total freed space (or "already clean")

If all caches are < 1 MiB, report "System already clean — nothing to free."
