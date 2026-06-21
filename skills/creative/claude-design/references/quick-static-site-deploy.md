# Quick Static Site Deployment (Caddy + scp)

When the deliverable is a single HTML file (info page, landing, temp site), this is the fastest deployment path — no Docker, no git push, no CI.

## Prerequisites
- Root SSH access to the server
- Caddy running on the host with a `root * /var/www/<dir>` + `file_server` block
- `sshpass` installed locally (or use `setsid` + `SSH_ASKPASS`)

## Deployment loop (under 30 seconds)

### 1. Create the HTML file locally
```bash
# edit: /opt/data/<project>/index.html
```

### 2. Copy to host and fix permissions (one step)
```bash
sshpass -p '<password>' scp -o StrictHostKeyChecking=no \
  /opt/data/<project>/index.html \
  root@<host>:/var/www/<dir>/index.html && \
sshpass -p '<password>' ssh root@<host> \
  "chmod 644 /var/www/<dir>/index.html && chmod 755 /var/www/<dir>"
```
**Why permissions matter:** `scp` preserves the local file's permissions. If the file was created by a Docker container process (e.g., Hermes in a container writing to a mounted volume), it may land on the host with 600 (root-only readable). Caddy (running as root or www-data) needs at least 644 to serve the file. Empty pages in the browser with the file confirmed present = permissions issue.

### 3. Fix permissions (if needed)
```bash
sshpass -p '<password>' ssh root@<host> \
  "chmod 644 /var/www/<dir>/index.html && chmod 755 /var/www/<dir>"
```

### 4. Add Caddy block (first time only)
```caddy
<subdomain>.<domain> {
    root * /var/www/<dir>
    file_server
}
```
Then: `ssh root@<host> "caddy reload --config /etc/caddy/Caddyfile"`

### 5. Verify
Open `http://<host>:8085/<dir>/` if port 8085 is configured as a file_server catch-all.

## Caddy config for catch-all HTTP port (useful for previews)
```caddy
http://:8085 {
    root * /var/www
    file_server
}
```
This makes any `/var/www/<dir>/index.html` available at `http://<host>:8085/<dir>/` without configuring individual subdomains.

## DNS fallback: nip.io
When DNS isn't configured (e.g., Reg.ru API bug prevents adding A-records), use nip.io:
```caddy
<name>.<host-ip>.nip.io {
    tls internal
    root * /var/www/<dir>
    file_server
}
```
Example: `sablino.91.132.57.16.nip.io` → resolves to `91.132.57.16` automatically.

**Limitation:** `tls internal` uses a self-signed cert — some browsers (Yandex Browser) reject it. HTTP on a custom port (8085) is more reliable for mobile users.

## Common failures
| Symptom | Cause | Fix |
|---------|-------|-----|
| Empty page in browser | File permissions 600 (root-only) | `chmod 644` |
| 404 | Caddy block missing or wrong path | Check `root * /var/www/<dir>` |
| DNS not resolving | No A-record for subdomain | Use nip.io or port 8085 catch-all |
| ERR_SSL_PROTOCOL_ERROR | Self-signed cert + strict browser | Use HTTP on port 8085 instead |
