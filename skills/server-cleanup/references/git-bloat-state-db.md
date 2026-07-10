# Git Bloat from Daily state.db Backups

## The Pattern

Hermes backup cron jobs often run `git -C /opt/data add -A && git -C /opt/data commit` as part of their routine. This commits the **full state.db** (~193 MB) and **configs-golden.tar.gz** (~49 MB) every single day.

After 10 daily commits, `.git` hits **675–700 MB** with almost no growth in actual content — it's just N full copies of the same large files, each snapshot being a complete copy rather than a delta.

## Why `git gc --aggressive` Doesn't Help

`git gc --aggressive --prune=now` re-packs loose objects into packfiles. But when the bloat comes from **large committed files** (not loose objects or unreachable commits), GC can't reclaim space:

- Each state.db snapshot is a distinct blob in the object store
- GC consolidates them into a packfile but the *data* is still there
- Typical result: **no net reduction** (689M → 694M in one real example, actually slightly grew from GC temp files)

## What Actually Works

### Option A: Rewrite History (destructive)

Removes old commits, keeping only the last N days:

```bash
cd /opt/data
git checkout --orphan temp main
git commit -m "Squashed: clean history from $(date +%Y-%m-%d)"
git branch -D main
git branch -m main
git reflog expire --expire=now --all
git gc --aggressive --prune=now
```

**⚠️ Rewrites ALL SHAs.** Any clone or reference to old SHAs breaks.

### Option B: Stop Using Git for Large Binary Backups

For state.db (193 MB growing by ~30 MB/day), git is the wrong tool. Switch to rotating file-based backups:

```bash
# In the backup cron, instead of git commit:
cp /opt/data/state.db /opt/data/backups/state.db.$(date +%Y%m%d)
# Then cleanup keeps only last 2 (already implemented in cleanup.sh)
```

### Option C: .gitignore state.db

Add to `/opt/data/.gitignore`:
```
state.db
state.db.*
*.tar.gz
```

Then manually purge the already-committed blobs from history (Option A).

## Detection

```bash
du -sh /opt/data/.git
git -C /opt/data rev-list --objects --all | \
  git -C /opt/data cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | \
  grep '^blob' | sort -k3 -rn | head -10
```

## Real-World Data

| Date | .git Size | Notes |
|------|-----------|-------|
| Jul 7 | 689 MB | ~10 daily commits, state.db (193 MB) + configs (49 MB) per commit |
| After GC | 694 MB | GC took 120+ seconds, **no** reduction |

## Pitfalls

- **GC timeout**: On a 689 MB `.git`, `git gc --aggressive` can take 2–5 minutes. Use `timeout=300` explicitly in terminal().
- **Don't GC during peak load**: CPU-intensive on large repos.
- **History rewrite breaks clones**: Anyone with a clone needs a fresh fetch.
- **state.db grows 30 MB/day**: Even a clean start re-bloats in weeks unless the backup strategy changes.
