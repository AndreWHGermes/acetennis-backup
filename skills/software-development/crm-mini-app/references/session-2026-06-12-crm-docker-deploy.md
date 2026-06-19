# Session: CRM Docker Deployment Flow (12.06.2026)

## What happened

Built a standalone CRM SPA (core-data.js + index.html) for the stairs business, then deployed it as an isolated Docker container on the host server behind Caddy reverse proxy.

## Docker delivery workflow

### Step 1: Build files in dev container
Files live at `/opt/data/stairs-miniapp/v3/` inside the Hermes container.

### Step 2: Copy to host
```bash
sshpass -p 'password' ssh root@host 'docker cp hermes-gateway:/opt/data/stairs-miniapp/v3/index.html /root/stairs-crm/'
sshpass -p 'password' ssh root@host 'docker cp hermes-gateway:/opt/data/stairs-miniapp/v3/core-data.js /root/stairs-crm/'
chmod 644 /root/stairs-crm/*   # CRITICAL: nginx:alpine worker can't read 600 files
```

### Step 3: Dockerfile
```dockerfile
FROM nginx:alpine
COPY . /usr/share/nginx/html/
EXPOSE 80
```

### Step 4: Build and run
```bash
docker build -t stairs-crm /root/stairs-crm/
docker run -d --name stairs-crm --restart always \
  --network project_network -p 8086:80 stairs-crm
```

### Step 5: Caddy registration
Add to `/etc/caddy/Caddyfile`:
```
crm.project.com {
    reverse_proxy 127.0.0.1:8086
}
```
Then `caddy reload --config /etc/caddy/Caddyfile` or `systemctl reload caddy`.

### Step 6: Verify
```bash
curl -s -k https://crm.project.com/ | head -5
```

## Pitfalls encountered

1. **Nginx alias does not work across container boundaries.** `location /crm/ { alias /opt/data/... }` fails because nginx runs as www-data and can't traverse `/opt/data`. Solution: copy files to `/var/www/html/crm/` or Dockerize.

2. **Chmod 644 required for nginx:alpine.** Files copied via `docker cp` retain 600 permissions (root-only). nginx:alpine worker reads files as nginx user → 403 Forbidden. Fix: `chmod 644` on host before docker build.

3. **Multiple `location` directives inside server block.** Appending `location /crm/ { ... }` after the closing `}` of a server block causes `nginx -t` to fail with "location directive is not allowed here". Always add new location blocks INSIDE an existing server block, or create a new server block for a new port.

4. **Caddy Let's Encrypt requires public DNS.** Subdomains without A records return 000. Workaround: use `*.server-ip.nip.io:port { tls internal; reverse_proxy ... }` for testing, or repoint an existing working subdomain.

## Role selection UX signal

User explicitly rejected a `<select>` dropdown in the top bar for role switching. Preferred design:
- **Landing page**: full-screen card layout with role options (emoji + name + description + arrow)
- **Inside app**: compact role label + "Сменить" button in top bar
- Switching returns to the landing page, user picks again
