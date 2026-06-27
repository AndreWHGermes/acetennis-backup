#!/usr/bin/env bash
set -euo pipefail

# server-cleanup — automated cleanup for Linux servers (bare-metal & container)
# Usage: ./cleanup.sh
# Designed for cron: runs all steps, skips unavailable subsystems gracefully.
# Extended: Docker, state.db backups, old kernels, SSH remote support.

HOME_DIR="${HOME:-/opt/data}"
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
  for dir in "$HOME_DIR/image_cache" "$HOME_DIR/cache"; do
    [ -d "$dir" ] || continue
    local before
    before=$(du -sh "$dir" 2>/dev/null | cut -f1)
    find "$dir" -type f -mtime +7 -delete 2>/dev/null || true
    find "$dir" -type d -empty -delete 2>/dev/null || true
    local after
    after=$(du -sh "$dir" 2>/dev/null | cut -f1)
    REPORT="${REPORT}• $dir: ${before} → ${after}\n"
  done
  # other profiles
  while IFS= read -r dir; do
    [ -d "$dir" ] || continue
    local before after
    before=$(du -sh "$dir" 2>/dev/null | cut -f1)
    find "$dir" -type f -mtime +7 -delete 2>/dev/null || true
    find "$dir" -type d -empty -delete 2>/dev/null || true
    after=$(du -sh "$dir" 2>/dev/null | cut -f1)
    REPORT="${REPORT}• $dir: ${before} → ${after}\n"
  done < <(find "$HOME_DIR/profiles" -maxdepth 3 \( -name image_cache -o -name cache \) -type d 2>/dev/null || true)
}

cleanup_old_logs() {
  local count
  count=$(find "$HOME_DIR" -maxdepth 3 -name "*.log" -mtime +14 -delete -print 2>/dev/null | wc -l)
  REPORT="${REPORT}• Old log files (*.log >14d): ${count} deleted\n"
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
  # Remove .new and .backup copies — never touch state.db itself
  for f in "$HOME_DIR/.hermes/state.db.new" "$HOME_DIR/.hermes/state.db.backup"*; do
    [ -f "$f" ] || continue
    s=$(stat -c%s "$f" 2>/dev/null || echo 0)
    size=$((size + s))
    rm -f "$f" 2>/dev/null || true
    count=$((count + 1))
  done
  # Remove pre-restart backup directory
  if [ -d "$HOME_DIR/hermes-pre-restart-backup" ]; then
    local dir_size
    dir_size=$(du -sh "$HOME_DIR/hermes-pre-restart-backup" 2>/dev/null | cut -f1)
    rm -rf "$HOME_DIR/hermes-pre-restart-backup" 2>/dev/null || true
    REPORT="${REPORT}• state.db copies: ${count} files + pre-restart-backup (${dir_size}) removed\n"
  else
    REPORT="${REPORT}• state.db copies: ${count} files (none or cleaned)\n"
  fi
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
