# Keeper Daily Backup Workflow

Full end-to-end daily backup procedure executed by the Keeper cron job.

## Steps

### 1. Git repository backup

```bash
cd /opt/data

# First-time: init + configure
git init
git config user.name "Hermes Keeper"
git config user.email "keeper@hermes.local"
git branch -m main

# CRITICAL: add permission-denied directories to .gitignore BEFORE git add
# These are often root-owned from host restores
echo "profiles.restored/" >> .gitignore
echo "secure-vault/" >> .gitignore
echo "vault/" >> .gitignore
echo "bormostats/" >> .gitignore
# If you forget this, git add -A will FAIL with "Permission denied"

# Stage all allowed files
git add -A

# Commit
git commit -m "Daily backup $(date +%Y-%m-%d) — Keeper cron"
```

### 2. SQLite backup (state.db)

**Prefer Python's `Connection.backup()` over `sqlite3` CLI** — the CLI binary is often absent in minimal containers.

```python
import sqlite3, os
from datetime import datetime

src = '/opt/data/state.db'
dst = f'/opt/data/backups/state.db.{datetime.now().strftime("%Y%m%d_%H%M%S")}'

src_conn = sqlite3.connect(src)
dst_conn = sqlite3.connect(dst)
src_conn.backup(dst_conn)  # consistent copy even with WAL mode
src_conn.close()
dst_conn.close()

print(f'BACKUP_OK: {dst} ({os.path.getsize(dst)/(1024*1024):.1f} MB)')
```

### 3. Configs + golden-library tarball

```bash
BACKUP_FILE="backups/configs-golden-$(date +%Y%m%d_%H%M%S).tar.gz"
tar -czf "$BACKUP_FILE" \
  --exclude='*.db' --exclude='*.db-shm' --exclude='*.db-wal' \
  --exclude='node_modules' --exclude='.venv' --exclude='.cache' \
  --exclude='audio_cache' --exclude='image_cache' \
  golden-library/ profiles/ config.yaml chains.json gateway_state.json \
  channel_directory.json SOUL.md ARCHITECTURE.md DESIGN_DNA.md \
  standards/ state/*.json
```

### 4. GitHub push (when auth is configured)

```bash
git remote add origin git@github.com:AndreWHGermes/AndreWHGermes.git
git push -u origin main
```

If push fails with `Permission denied (publickey)` — the SSH key needs to be added to the GitHub account.

### 5. .gitignore essentials

```gitignore
# Secrets
auth.json
auth.lock
*.token
**/.env

# SSH keys
**/.ssh/

# Restored profiles (root-owned, inaccessible)
profiles.restored/

# Vaults (root-owned, inaccessible)
secure-vault/
vault/

# Embedded git repos (subprojects with own .git)
bormostats/

# Large binaries
*.db
*.db-shm
*.db-wal
**/audio_cache/
**/image_cache/
**/models_dev_cache.json
**/sessions/

# Dependencies
node_modules/
.venv/
__pycache__/

# Runtime
**/cron/
**/hooks/
**/logs/
backups/
```

## Pitfalls

- **`git add -A` fails silently-ish on root-owned directories** — directories like `profiles.restored/`, `secure-vault/`, `vault/` may be owned by `root:root` with mode `700`. `git add -A` errors out. Add them to `.gitignore` first.
- **`sqlite3` binary not found** — use Python's `sqlite3.Connection.backup()` instead. It's always available and handles WAL mode correctly.
- **GitHub SSH key not added to account** — the ed25519 key exists but may not be registered at github.com. Test with `ssh -T git@github.com`.
- **No GitHub token** — check `~/.hermes/.env`, `~/.git-credentials`, and `GITHUB_TOKEN` env var. None may be set.
- **PostgreSQL is usually not installed** — the system runs on SQLite. The `business_machine` database reference in the cron prompt refers to state.db.
- **`bormostats/` is an embedded git repo** — the `bormostats/` directory contains its own `.git`, causing `git add -A` to emit `warning: adding embedded git repository: bormostats`. Fix: add `bormostats/` to `.gitignore` and `git rm --cached bormostats` if already staged.
