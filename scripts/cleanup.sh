#!/usr/bin/env bash
# NB: Intentionally NOT using set -e — every command is guarded with || true
# where failure is acceptable. set -e with pipefail causes silent exits on
# pipeline edge cases (empty globs, grep no-match, ls on missing patterns).
set -u
shopt -s nullglob  # empty globs expand to nothing, not literal patterns

# server-cleanup — automated cleanup for Linux servers (bare-metal & container)
# Usage: ./cleanup.sh
# Designed for cron: runs all steps, skips unavailable subsystems gracefully.
# Extended: Docker, state.db backups, old kernels, SSH remote support.
# NOTE: After patching this skill's script, re-copy to the installed location:
#   cp "$(skill_view server-cleanup file_path=scripts/cleanup.sh)/scripts/cleanup.sh" /opt/data/scripts/cleanup.sh

HOME_DIR="${HOME:-/opt/data/home}"
# ROOT_DIR — parent of HOME, where data-level caches and state.db live
# in container setups (e.g. HOME=/opt/data/home, ROOT=/opt/data)
ROOT_DIR="$(dirname "$HOME_DIR")"
[ "$ROOT_DIR" = "/" ] && ROOT_DIR="$HOME_DIR"  # bare-metal: HOME is the root
REPORT=""

cleanup_tmp() {
  local before after
  before=$(du -sh /tmp 2>/dev/null | cut -f1)
  # Primary: files not accessed in 1 day
  find /tmp -type f -atime +1 -delete 2>/dev/null || true
  # Secondary: files with anomalously old mtime (e.g. unpacked .tgz archives
  # that set timestamps to 1985, or stale build artifacts).  -atime can miss
  # these when diagnostic commands (du, ls, stat) bumped the access time.
  # -mtime +60 is safe — no legitimately-current file has mtime > 60 days.
  find /tmp -type f -mtime +60 -delete 2>/dev/null || true
  find /tmp -type d -empty -delete 2>/dev/null || true
  after=$(du -sh /tmp 2>/dev/null | cut -f1)
  REPORT="${REPORT}• /tmp: ${before} → ${after}\n"
}

cleanup_apt() {
  local before after
  before=$(du -sh /var/cache/apt 2>/dev/null | cut -f1 || echo "N/A")
  apt-get clean 2>/dev/null && after=$(du -sh /var/cache/apt 2>/dev/null | cut -f1) || after="skipped"
  [ "$after" = "skipped" ] && apk cache clean 2>/dev/null && after="(apk cleaned)" || true
  REPORT="${REPORT}• apt cache: ${before} → ${after}\n"
}

cleanup_lang_caches() {
  local pip_before="" pip_after=""
  pip cache purge 2>/dev/null || pip3 cache purge 2>/dev/null || true
  uv cache clean 2>/dev/null || true
  # Also clean root-level uv cache if ROOT != HOME (container setups)
  if [ "$ROOT_DIR" != "$HOME_DIR" ] && [ -d "$ROOT_DIR/.cache/uv" ]; then
    rm -rf "$ROOT_DIR/.cache/uv"/* 2>/dev/null || true
  fi
  npm cache clean --force 2>/dev/null || true
  pnpm store prune 2>/dev/null || true
  yarn cache clean 2>/dev/null || true
  REPORT="${REPORT}• Language caches: pip/uv/npm/pnpm/yarn cleaned\n"
}

cleanup_journal() {
  if command -v journalctl &>/dev/null; then
    local before after
    before=$(journalctl --disk-usage 2>/dev/null | grep -oP '[\d.]+[KMG]?' || echo "?")
    journalctl --vacuum-time=3d 2>/dev/null || true
    after=$(journalctl --disk-usage 2>/dev/null | grep -oP '[\d.]+[KMG]?' || echo "?")
    REPORT="${REPORT}• journalctl: ${before} → ${after}\n"
  else
    REPORT="${REPORT}• journalctl: not available (container)\n"
  fi
}

cleanup_hermes_caches() {
  # Check at BOTH HOME level and ROOT level — caches often live at
  # the data root (parent of HOME) in container setups
  local cache_targets=("$HOME_DIR/image_cache" "$HOME_DIR/cache")
  if [ "$ROOT_DIR" != "$HOME_DIR" ]; then
    cache_targets+=("$ROOT_DIR/image_cache" "$ROOT_DIR/cache")
  fi
  for dir in "${cache_targets[@]}"; do
    [ -d "$dir" ] || continue
    local before
    before=$(du -sh "$dir" 2>/dev/null | cut -f1)
    find "$dir" -type f -mtime +7 -delete 2>/dev/null || true
    find "$dir" -type d -empty -delete 2>/dev/null || true
    local after
    after=$(du -sh "$dir" 2>/dev/null | cut -f1)
    REPORT="${REPORT}• $dir: ${before} → ${after}\\n"
  done
  # other profiles
  while IFS= read -r dir; do
    [ -d "$dir" ] || continue
    local before after
    before=$(du -sh "$dir" 2>/dev/null | cut -f1)
    find "$dir" -type f -mtime +7 -delete 2>/dev/null || true
    find "$dir" -type d -empty -delete 2>/dev/null || true
    after=$(du -sh "$dir" 2>/dev/null | cut -f1)
    REPORT="${REPORT}• $dir: ${before} → ${after}\\n"
  done < <(find "$HOME_DIR/profiles" -maxdepth 3 \( -name image_cache -o -name cache \) -type d 2>/dev/null || true)
  # also check profiles under ROOT_DIR if different
  if [ "$ROOT_DIR" != "$HOME_DIR" ]; then
    while IFS= read -r dir; do
      [ -d "$dir" ] || continue
      local before after
      before=$(du -sh "$dir" 2>/dev/null | cut -f1)
      find "$dir" -type f -mtime +7 -delete 2>/dev/null || true
      find "$dir" -type d -empty -delete 2>/dev/null || true
      after=$(du -sh "$dir" 2>/dev/null | cut -f1)
      REPORT="${REPORT}• $dir: ${before} → ${after}\\n"
    done < <(find "$ROOT_DIR/profiles" -maxdepth 3 \( -name image_cache -o -name cache \) -type d 2>/dev/null || true)
  fi
}

cleanup_old_logs() {
  local count=0

  # Standard logs under $HOME
  count=$((count + $(find "$HOME_DIR" -maxdepth 3 -name "*.log" -mtime +14 -delete -print 2>/dev/null | wc -l)))

  # Root-level logs (/opt/data/logs/)
  if [ "$ROOT_DIR" != "$HOME_DIR" ] && [ -d "$ROOT_DIR/logs" ]; then
    local root_count
    root_count=$(find "$ROOT_DIR/logs" -maxdepth 2 -name "*.log.*" -mtime +7 -delete -print 2>/dev/null | wc -l)
    root_count=$((root_count + $(find "$ROOT_DIR/logs" -maxdepth 2 -name "*.log" -mtime +14 -delete -print 2>/dev/null | wc -l)))
    count=$((count + root_count))
  fi

  # Profile logs directories (e.g. /opt/data/profiles/rlm-analyst/logs/)
  if [ -d "$ROOT_DIR/profiles" ]; then
    local profile_count
    profile_count=$(find "$ROOT_DIR/profiles" -maxdepth 4 -type d -name logs \
      -exec sh -c 'find "$1" -type f -mtime +14 -delete -print' _ {} \; 2>/dev/null | wc -l)
    count=$((count + profile_count))
  fi

  REPORT="${REPORT}• Old log files: ${count} deleted\\n"
}

cleanup_docker() {
  if command -v docker &>/dev/null; then
    local before after
    before=$(docker system df 2>/dev/null | grep 'Images' | awk '{print $4}' || echo "?")
    # Remove exited containers
    docker container prune -f 2>/dev/null || true
    # Remove dangling images (<none>:<none>)
    docker image prune -f 2>/dev/null || true
    # Remove build cache
    docker builder prune -f 2>/dev/null || true
    after=$(docker system df 2>/dev/null | grep 'Images' | awk '{print $4}' || echo "?")
    REPORT="${REPORT}• Docker: reclaimable ${before} → ${after} (exited containers + dangling images)\n"
  else
    REPORT="${REPORT}• Docker: not available\n"
  fi
}

cleanup_state_db_copies() {
  local count=0 size=0
  # Check HOME-level .hermes dir first
  for f in "$HOME_DIR/.hermes/state.db.new" "$HOME_DIR/.hermes/state.db.backup"*; do
    [ -f "$f" ] || continue
    s=$(stat -c%s "$f" 2>/dev/null || echo 0)
    size=$((size + s))
    rm -f "$f" 2>/dev/null || true
    count=$((count + 1))
  done
  # Also check root-level state.db backups (container setups: state.db lives at /opt/data/)
  if [ "$ROOT_DIR" != "$HOME_DIR" ]; then
    for f in "$ROOT_DIR/state.db.new" "$ROOT_DIR/state.db.backup"* "$ROOT_DIR/state.db.corrupt."* "$ROOT_DIR/state.db.repair_bak" "$ROOT_DIR/state.db.vac_bak-"* "$ROOT_DIR/state.db.recovered"*; do
      [ -f "$f" ] || continue
      s=$(stat -c%s "$f" 2>/dev/null || echo 0)
      size=$((size + s))
      rm -f "$f" 2>/dev/null || true
      count=$((count + 1))
    done
  fi
  # Remove pre-restart backup directory (at either level)
  for d in "$HOME_DIR/hermes-pre-restart-backup" "$ROOT_DIR/hermes-pre-restart-backup"; do
    if [ -d "$d" ]; then
      local dir_size
      dir_size=$(du -sh "$d" 2>/dev/null | cut -f1)
      rm -rf "$d" 2>/dev/null || true
      REPORT="${REPORT}• state.db copies: pre-restart-backup (${dir_size}) removed from $d\\n"
    fi
  done
  if [ "$count" -gt 0 ]; then
    REPORT="${REPORT}• state.db copies: ${count} files cleaned\\n"
  else
    REPORT="${REPORT}• state.db copies: 0 files (none or cleaned)\\n"
  fi
}

# Clean old daily cron backups in /opt/data/backups/
# Keeps last 2 state.db backups + last 2 configs-golden backups
cleanup_old_backups() {
  local backup_dir="$ROOT_DIR/backups"
  [ -d "$backup_dir" ] || { REPORT="${REPORT}• Old backups: $backup_dir not found\\n"; return; }

  local before after
  before=$(du -sh "$backup_dir" 2>/dev/null | cut -f1)

  # Keep last 2 state.db backups
  local state_count=0
  state_count=$(ls -1t "$backup_dir"/state.db.* 2>/dev/null | wc -l)
  if [ "$state_count" -gt 2 ]; then
    ls -1t "$backup_dir"/state.db.* 2>/dev/null | tail -n +3 | while IFS= read -r f; do
      rm -f "$f" 2>/dev/null || true
    done
    local removed=$((state_count - 2))
    REPORT="${REPORT}• Old backups: removed ${removed} state.db backups (kept latest 2)\\n"
  fi

  # Keep last 2 configs-golden backups
  local cfg_count=0
  cfg_count=$(ls -1t "$backup_dir"/configs-golden-*.tar.gz 2>/dev/null | wc -l)
  if [ "$cfg_count" -gt 2 ]; then
    ls -1t "$backup_dir"/configs-golden-*.tar.gz 2>/dev/null | tail -n +3 | while IFS= read -r f; do
      rm -f "$f" 2>/dev/null || true
    done
    local removed=$((cfg_count - 2))
    REPORT="${REPORT}• Old backups: removed ${removed} configs-golden backups (kept latest 2)\\n"
  fi

  after=$(du -sh "$backup_dir" 2>/dev/null | cut -f1)
  [ "$before" != "$after" ] && REPORT="${REPORT}• Backup dir: ${before} → ${after}\\n"
}

cleanup_old_kernels() {
  if command -v dpkg &>/dev/null; then
    local current
    current=$(uname -r)
    local old_kernels
    old_kernels=$(dpkg -l 'linux-image-*' 2>/dev/null | grep '^ii' | awk '{print $2}' | grep -v "$current" || true)
    if [ -n "$old_kernels" ]; then
      local count
      count=$(echo "$old_kernels" | wc -l)
      # Don't remove inside cleanup.sh — too destructive for cron. Flag it.
      REPORT="${REPORT}• Old kernels: ${count} found (current=${current}). Remove manually: apt remove --purge -y ${old_kernels//$'\n'/ }\n"
    else
      REPORT="${REPORT}• Old kernels: none (only ${current} active)\n"
    fi
  else
    REPORT="${REPORT}• Old kernels: dpkg not available\n"
  fi
}

disk_before=$(df -h / 2>/dev/null | tail -1 | awk '{print $4}')

echo "=== Server Cleanup ==="
echo "Started: $(date -Iseconds)"
echo ""

cleanup_docker
cleanup_state_db_copies
cleanup_old_backups
cleanup_old_kernels
cleanup_tmp
cleanup_apt
cleanup_lang_caches
cleanup_journal
cleanup_hermes_caches
cleanup_old_logs

disk_after=$(df -h / 2>/dev/null | tail -1 | awk '{print $4}')

echo ""
echo "=== Summary ==="
echo -e "$REPORT"
echo "Disk available: ${disk_before} → ${disk_after}"
echo "Finished: $(date -Iseconds)"
