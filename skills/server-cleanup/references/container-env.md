# Container Environment Quirks for Server Cleanup

When running inside a Docker/OCI container (common for Hermes), several
standard Linux cleanup tools are unavailable. This reference documents
what to expect and how to adapt gracefully.

## Missing Subsystems

| Subsystem | Symptom | Mitigation |
|---|---|---|
| `journalctl` | `command not found` | Skip — no syslog daemon in most containers. Logs go to container stdout/stderr managed by the runtime. |
| `apt-get clean` | `command not found` | Alpine: use `apk cache clean`. Distroless: skip. Debian slim: should work. |
| `pip` | `no module named pip` | PEP 668 — use `uv` or `pip3`. Or skip — uv manages its own cache. |

## Cache Locations Specific to Container Hermes

Hermes runs from `/opt/data` in this environment. Cache directories:

- `/opt/data/image_cache` — downloaded images/thumbnails
- `/opt/data/cache` — general Hermes cache
- `/opt/data/profiles/<name>/image_cache` — per-profile caches
- `/opt/data/.npm` — npm cache (tiny or absent)
- `/opt/data/.cache/uv` — uv cache (often absent)
- `/opt/data/.cache/pip` — pip cache (often absent, PEP 668)

## Detection Pattern

Use `command -v` to probe for tools instead of assuming they exist:

```bash
if command -v journalctl &>/dev/null; then
  journalctl --vacuum-time=3d
fi
```

Check for directories with `[ -d "$dir" ]` before traversing them.
Redirect all deletion output to `/dev/null` to keep cron reports clean.
