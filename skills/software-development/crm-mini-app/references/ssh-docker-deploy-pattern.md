# SSH + ASKPASS Docker Deployment Pattern

When the Hermes container needs to push updated static files to a production nginx container running on the Docker host, and the host SSH requires password auth:

## Prerequisites

- SSH password known (e.g. `@ceTenn1s` for root@91.132.57.16)
- `sshpass` IS NOT needed — use `SSH_ASKPASS` + `setsid` or `pty=true`
- The dev file already lives on the host filesystem because `/root/.hermes` on the host = `/opt/data` inside the container (bind mount)

## One-Command File Copy + Reload

```bash
ssh -o StrictHostKeyChecking=no \
  -o PasswordAuthentication=yes \
  -o PreferredAuthentications=password \
  root@HOST_IP \
  "docker cp /root/.hermes/path/to/file.html CONTAINER_NAME:/usr/share/nginx/html/ && \
   docker exec CONTAINER_NAME chmod 644 /usr/share/nginx/html/file.html && \
   docker exec CONTAINER_NAME nginx -s reload && \
   echo 'DONE'"
```

## Requirements in terminal()

- Must use `pty=true` for SSH password prompt to work
- SSH_ASKPASS does NOT reliably work from inside a container (requires X11 DISPLAY)
- With `pty=true`, SSH reads the password from the PTY and authenticates
- Timeout should be 15-30s (SSH connects in ~1s, docker cp is instant)

## Verification After Deploy

```bash
curl -s -I https://example.com/ | grep -E "content-length|last-modified"
```

Compare content-length against expected file size. If size matches old version, the copy didn't take effect.

## Common Failures

1. **PTY not set** → SSH hangs on password prompt → timeout → "Permission denied"
2. **Wrong container path** → `docker cp` succeeds but to wrong directory → verify with `docker exec CONTAINER_NAME ls -la /usr/share/nginx/html/`
3. **Old permissions** → nginx returns 403 (nginx worker=nobody can't read 600 files) → run `chmod 644` immediately after `docker cp`
4. **Caddy doesn't serve updated file** → Caddy caches internally, check via `curl -I` for content-length change. If unchanged, nginx reload didn't apply
