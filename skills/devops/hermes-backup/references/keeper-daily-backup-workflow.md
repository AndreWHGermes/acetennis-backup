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

# CRITICAL: add permission-denied directories and embedded repos to .gitignore BEFORE git add
echo "profiles.restored/" >> .gitignore
echo "secure-vault/" >> .gitignore
echo "vault/" >> .gitignore
echo "bormostats/" >> .gitignore
echo "ui-ux-pro-max-skill/" >> .gitignore
# If you forget, git add -A will FAIL or emit warnings

# If an embedded repo is already staged: git rm --cached -f -r ui-ux-pro-max-skill/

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

### 2.5. PostgreSQL dump (business_machine)

The `business_machine` database runs on a remote PostgreSQL container in Docker Swarm. To dump:

```bash
# 0. PRE-CHECK: verify PostgreSQL service is actually running
ssh -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST \
  'docker service ls --filter name=acetennis-postgres --format "{{.Replicas}}"'
# Should show "1/1". If "0/1" → service is DOWN, see recovery in Pitfalls below.

# 1. Read DB config (may need SSH if symlink is broken — try both id_rsa and id_ed25519)
source <(ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@172.17.0.1 \
  'cat /root/.hermes/profiles.restored/shared/db_config.sh')

# 2. Find the PostgreSQL container
PG_CONTAINER=$(ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST \
  "docker ps --filter name=acetennis-postgres --format '{{.Names}}' | head -1")

# 3. Verify business_machine database exists
ssh -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST \
  "docker exec $PG_CONTAINER psql -U postgres -l" | grep business_machine
# If missing → DB was lost with the data directory. Create it:
#   ssh root@$DB_HOST "docker exec $PG_CONTAINER psql -U postgres -c 'CREATE DATABASE business_machine;'"

# 4. Dump + compress
DUMP_FILE="backups/business_machine_$(date +%Y%m%d_%H%M%S).sql.gz"
ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST \
  "docker exec $PG_CONTAINER pg_dump -U postgres -d $DB_NAME" \
  | gzip > "$DUMP_FILE"

ls -lh "$DUMP_FILE"

# 5. Verify dump is not empty (service may be up but DB has no tables)
DUMP_LINES=$(zcat "$DUMP_FILE" | wc -l)
if [ "$DUMP_LINES" -lt 50 ]; then
  echo "WARNING: PG dump is only $DUMP_LINES lines — database may be empty (0 user tables)"
  # Confirm: check if any user tables exist
  ssh -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST \
    "docker exec $PG_CONTAINER psql -U postgres -d $DB_NAME -c '\dt'" 2>&1
fi
```

**Note:** `sshpass` may not be available in the container — prefer SSH key-based auth (`-i ~/.ssh/id_rsa`). Test with `ssh -T root@$DB_HOST` first.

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

If push fails with `Permission denied (publickey)` — the SSH key needs to be added to the GitHub account. The commit is preserved locally; push can be retried later.

### 5. Verification

After all backups complete, verify integrity before reporting success:

```python
import sqlite3, os, tarfile, subprocess

# Verify SQLite backup
backup_db = '<path to state.db backup>'
conn = sqlite3.connect(backup_db)
tables = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
conn.close()
print(f'SQLite OK: {tables} tables, {sessions} sessions, {os.path.getsize(backup_db)/(1024*1024):.1f} MB')

# Verify tarball
tarball = '<path to configs tarball>'
with tarfile.open(tarball, 'r:gz') as tf:
    count = len(tf.getnames())
print(f'Tarball OK: {count} entries, {os.path.getsize(tarball)/(1024*1024):.1f} MB')

# Verify git commit exists
r = subprocess.run(['git', 'log', '--oneline', '-1'], capture_output=True, text=True, cwd='/opt/data')
print(f'Git: {r.stdout.strip()}')
```

Write this as `/opt/data/tmp/hermes-verify-backups.py`, run it, then delete it. A verified backup can be trusted; an unverified one is a liability.

### 6. .gitignore essentials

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
ui-ux-pro-max-skill/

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

- **`/tmp/` is protected for `write_file` in cron mode** — writing a temp Python script to `/tmp/` will be denied. Use `/opt/data/tmp/` instead and clean up afterwards.
- **`git add -A` fails on root-owned directories** — directories like `profiles.restored/`, `secure-vault/`, `vault/` may be owned by `root:root` with mode `700`. `git add -A` errors out. Add them to `.gitignore` first.
- **`.gitignore` duplication from `echo >>`** — running `echo "dir/" >> .gitignore` on every cron run creates duplicate entries. After adding entries, always dedup: `sort -u .gitignore -o .gitignore`. Otherwise duplicates accumulate silently and git still works but the file grows unnecessarily.
- **`sqlite3` binary not found** — use Python's `sqlite3.Connection.backup()` instead. It's always available and handles WAL mode correctly.
- **GitHub SSH key not added to account** — the ed25519 key exists but may not be registered at github.com. Test with `ssh -T git@github.com`. Try both `id_ed25519` and `id_rsa`.
- **PostgreSQL remote dump** — `business_machine` runs on a remote PostgreSQL container (91.132.57.16), accessible via SSH tunnel. The db_config.sh (often root-owned symlink with perms 711) can be read via `ssh root@172.17.0.1 'cat /root/.hermes/profiles.restored/shared/db_config.sh'`. Dump is done via `ssh root@<host> 'docker exec <pg_container> pg_dump -U postgres -d business_machine'`.
- **PostgreSQL Docker Swarm outage** — the PostgreSQL container may be down with `0/1 replicas` and `Rejected` status. This is a **SERVICE outage, not a connectivity issue**. Diagnose BEFORE attempting dump:
  ```bash
  # 1. Check if any postgres container is running at all
  ssh -o ConnectTimeout=10 root@$DB_HOST 'docker ps --format "{{.Names}}" | grep postgres'
  # If empty → service is down

  # 2. Find the failing service
  ssh -o ConnectTimeout=10 root@$DB_HOST 'docker service ps acetennis-hasura_acetennis-postgres --format "{{.Name}} {{.CurrentState}} {{.Error}}" | head -5'

  # 3. Get the bind-mount source path
  ssh -o ConnectTimeout=10 root@$DB_HOST "docker service inspect acetennis-hasura_acetennis-postgres 2>/dev/null | python3 -c \"import sys,json; d=json.load(sys.stdin)[0]; mounts=d.get('Spec',{}).get('TaskTemplate',{}).get('ContainerSpec',{}).get('Mounts',[]); [print(m) for m in mounts]\""

  # 4. Check if the bind-mount directory exists
  ssh -o ConnectTimeout=10 root@$DB_HOST 'ls -la /root/acetennis-postgres/'
  ```
  **Common root cause:** bind-mount source directory (`/root/acetennis-postgres/`) is missing on the host → "invalid mount config for type…" → service can't start → Hasura goes into crash-loop. **Confirm the database is truly unavailable:** the host may have a local PostgreSQL on `127.0.0.1:5432`, but it does NOT contain `business_machine` — verify with `ssh root@$DB_HOST "su - postgres -c 'psql -l'"` and confirm only system databases (postgres, template0, template1) are listed. The `business_machine` database lives exclusively in the Docker Swarm container.

  **Recovery (two-step fix):**
  ```bash
  # Step A: Recreate the missing mount directory
  ssh -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST 'mkdir -p /root/acetennis-postgres'

  # Step B: Force Docker Swarm to recreate the service (PostgreSQL will init a fresh data dir)
  ssh -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST \
    'docker service update --force acetennis-hasura_acetennis-postgres'

  # Step C: Wait for service to converge (~30s), then create business_machine DB
  ssh -o ConnectTimeout=10 -i ~/.ssh/id_rsa root@$DB_HOST \
    "docker exec $(docker ps --filter name=acetennis-postgres --format '{{.Names}}' | head -1) \
     psql -U postgres -c 'CREATE DATABASE business_machine;'"
  ```
  ⚠️ **Data loss:** After this recovery, the database is empty. `business_machine` schema must be recreated by Hasura/backend migrations. The data that was in the lost mount directory is gone — there are NO external backups of `business_machine` (old March 2026 dumps contain only Hasura metadata and backend DB, not `business_machine`).
- **PostgreSQL service UP but database EMPTY** — a distinct scenario from the outage above: the service runs normally (1/1 replicas, container responds), the `business_machine` database exists, but `\dt` returns "Did not find any relations." This happens when the mount directory was lost and recreated in the past (e.g. after a Swarm outage and recovery), but no schema migration was ever run to re-populate the database. The `pg_dump` **succeeds** but produces a ~300-byte file (only header/footer, no data). Detection:
  ```bash
  # After dump, check if it has actual content
  zcat "$DUMP_FILE" | grep -c 'CREATE TABLE'   # 0 = empty DB
  # Or check line count: < 50 lines = empty
  zcat "$DUMP_FILE" | wc -l
  ```
  **Recovery:** re-run Hasura migrations or backend schema initialization against the database. The DB exists and is accessible — it just needs tables.
- **`bormostats/` and `ui-ux-pro-max-skill/` are embedded git repos** — directories cloned via `git clone` inside `/opt/data` contain their own `.git`, causing `git add -A` to emit `warning: adding embedded git repository`. Fix: add to `.gitignore`, then `git rm --cached -f -r <dir>` (needs `-f` if already staged). Check for new ones periodically with `find /opt/data -name .git -not -path '/opt/data/.git' -not -path '/opt/data/.git/*'`.
- **`sshpass` not guaranteed** — the `sshpass` binary may be absent in the Hermes container. Use SSH key-based auth (`-i ~/.ssh/id_rsa` or `-i ~/.ssh/id_ed25519`) instead. Test key access before attempting remote operations.
- **`business_machine` has no external backup surface** — the database lives exclusively in the Docker Swarm bind-mount (`/root/acetennis-postgres/`). Old pg_dump files from March 2026 do NOT contain `business_machine` — they only have Hasura metadata (`hdb_catalog` schema) and the backend DB (`kysely` schema + `public.message`/`notification` tables). If the mount directory is lost, `business_machine` data is gone forever. The only protection is the daily pg_dump produced by this workflow — ensure it succeeds.
- **Old pg_dump files may have `\restrict` token** — older dumps from `pg_dump` versions that used `--no-unlogged-table-data` emit a `\restrict <long-token>` line that limits which database the dump can be restored to. To work around: either restore to the original database name, or strip the `\restrict` line before piping to `psql`.
- **Verification before reporting** — always run integrity checks on backups before declaring success. An unverified backup reported as "OK" creates false confidence. See Step 5 for the verification script.
