---
name: nginx-cloudflare-setup
description: "Use when setting up or repairing Nginx static file serving + Cloudflare Tunnel for Mini Apps. Covers nginx config, static directory setup, tunnel creation, and health checks."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [nginx, cloudflare, tunnel, mini-app, static]
    related_skills: [stair-bot-deployment, stair-bot-rules]
---

# Nginx + Cloudflare Tunnel — Static Mini App Setup

## Overview

Pattern for serving static Mini App files (HTML/CSS/JS/Three.js) behind HTTPS via Cloudflare Tunnel. Used by Stair Bot (@Stairsmaster_bot).

⚠️ Cloudflare Tunnel URLs are **ephemeral** — they die when the tunnel process dies or after ~days. Always check health before assuming the URL works.

## When to Use

- Configuring Nginx for static file serving
- Creating/recreating Cloudflare Tunnel for Mini App HTTPS
- Diagnosing 404 errors on Mini App
- Setting up new Mini App for a bot
- Setting up Nginx as reverse proxy for web services (Flask/Express/bot proxy servers)
- Exposing an internal service port via Nginx when Docker doesn't map it to host

## Nginx Configuration

### Static file server (port-based)
```nginx
# /etc/nginx/sites-available/stair-mini-app
server {
    listen 8081;
    server_name _;
    
    root /var/www/html/stair-mini-app/;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

Enable and test:
```bash
ln -sf /etc/nginx/sites-available/stair-mini-app /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
```

### Health check (Nginx itself)
```bash
curl -s -o /dev/null -w '%{http_code}' http://localhost:8081/
# Expected: 200
```

## Cloudflare Tunnel

### Install cloudflared
```bash
which cloudflared || (curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o /usr/local/bin/cloudflared && chmod +x /usr/local/bin/cloudflared)
```

### Create tunnel (ephemeral)
```bash
cloudflared tunnel --url http://localhost:8081
```
This runs in foreground. For background:
```bash
nohup cloudflared tunnel --url http://localhost:8081 > /var/log/cloudflared.log 2>&1 &
```

### Create tunnel via terminal tool (preferred — Hermes tracks the process)
```bash
terminal(background=true, command="cloudflared tunnel --url http://localhost:5555 2>/tmp/tunnel.log")
# Then in a separate terminal call:
sleep 10 && grep -oP 'https?://[a-z-]+\.trycloudflare\.com' /tmp/tunnel.log | tail -1
```

⚠️ **Cloudflared outputs the URL to stderr**, not stdout. The `2>/tmp/tunnel.log` redirection is REQUIRED. Without it, terminal() captures stdout only and the URL is invisible.

### Get tunnel URL
```bash
grep -oP 'https?://[a-z-]+\.trycloudflare\.com' /var/log/cloudflared.log | tail -1

# Or from stderr capture:
grep -oP 'https?://[a-z-]+\.trycloudflare\.com' /tmp/tunnel.log | tail -1
```

### Update bot's MINI_APP_URL
Edit the URL in the bot config. Example:
```python
# In main.py or config.py
MINI_APP_URL = "https://cornwall-reward-debian-dream.trycloudflare.com"
```

## Full Repair Sequence (when Mini App is 404 / dead tunnel)

```bash
# 1. Check local Nginx
curl -s -o /dev/null -w '%{http_code}' http://localhost:8081/
# If → 200? Skip to step 3. If → non-200? Fix Nginx first.

# 2. Fix Nginx if needed
nginx -t && systemctl reload nginx
curl -s -o /dev/null -w '%{http_code}' http://localhost:8081/

# 3. Kill old tunnel
pkill -f cloudflared 2>/dev/null

# 4. Start new tunnel
nohup cloudflared tunnel --url http://localhost:8081 > /var/log/cloudflared.log 2>&1 &
sleep 3

# 5. Get new URL
TUNNEL_URL=$(grep -oP 'https?://[a-z-]+\.trycloudflare\.com' /var/log/cloudflared.log | tail -1)
echo "New URL: $TUNNEL_URL"

# 6. Verify tunnel proxying
curl -s -o /dev/null -w '%{http_code}' "$TUNNEL_URL/"
# Expected: 200

# 7. Update in bot code
# Edit main.py to set new MINI_APP_URL
```

## Common Pitfalls

1. **Tunnel URL without trailing slash drops query params** — Cloudflare 301 redirect strips them. Always use trailing slash: `https://url.com/` not `https://url.com`.

2. **Nginx root path must match exactly** — `/var/www/html/stair-mini-app/` (with trailing slash in config) vs `/var/www/html/stair-mini-app` (without) matters. The index.html must be directly in that directory, not in a subfolder.

3. **Tunnel dies silently** — no notification when cloudflared stops. Always check: `pgrep cloudflared` or `curl -sI https://url.com`.

4. **Port conflicts** — if another service uses port 8081, Nginx won't start. Check `ss -tlnp | grep 8081`.

7. **cloudflared URL goes to stderr** — `cloudflared tunnel --url ...` prints the tunnel URL to **stderr**, not stdout. When capturing via terminal, always redirect stderr: `cloudflared tunnel --url ... 2>/tmp/tunnel.log`. Using `>` alone or terminal() default capture will get 0 output and the URL will seem missing.

8. **Docker port isolation** — services running inside Docker (Nginx on 8083, etc.) listen on 0.0.0.0:8083 INSIDE the container but are NOT visible from the host machine unless Docker port mapping was configured at container creation (`-p 8083:8083`). Verify with: `ss -tlnp | grep 8083` — shows the port INSIDE. From host, invisible. Fix: add iptables rule inside container: `iptables -A INPUT -p tcp --dport 8083 -j ACCEPT`, OR recreate container with port mapping. For quick external access without host changes, use Cloudflare Tunnel directly.

9. **Tunnel for Flask/API backend** — when exposing an API server (not static files), point tunnel directly to the backend port:

10. **WordPress блокирует загрузку .apk** — WordPress REST API не разрешает загрузку файлов `.apk` (ошибка `rest_upload_sideload_error`, 500). Решение: не загружать через WP админку. Класть файлы напрямую в nginx root:
    ```bash
    sudo cp app-release.apk /var/www/apk/hermes_voice.apk
    ```
    Nginx должен иметь location, который работает ДО передачи запроса в WordPress (например `location /apk/ { alias /var/www/apk/; }`). Проверить что location стоит ПЕРЕД общим `location /`.

## Reference Files

| File | Content |
|------|---------|
| `references/voice-relay-macrodroid.md` | Voice relay via MacroDroid + Cloudflare Tunnel + Flask proxy — architecture, wake-word filtering, setup, and MacroDroid limitations

**⚠️ For continuous voice:** Use `flutter-voice-companion` skill (new Flutter APK) instead of MacroDroid.

- [ ] `curl http://localhost:8081/` returns 200 (Nginx is working)
- [ ] `curl https://<tunnel-url>/` returns 200 (Tunnel is working)
- [ ] `pgrep cloudflared` returns a PID (tunnel process alive)
- [ ] Bot's MINI_APP_URL matches the current tunnel URL
- [ ] Bot responds with inline 3D button and it opens correctly

## Remote Windows Access (for APK builds, BotFather operations)

When the user's Windows PC needs remote access for Flutter APK builds or BotFather setup:

### Chrome Remote Desktop (preferred)
1. User opens Chrome → https://remotedesktop.google.com/access
2. Sets up Remote Access with PIN
3. Agent connects and sees full desktop

**Troubleshooting "Windows Installer Service" errors:**
1. `services.msc` → Windows Installer → Manual → Start
2. Retry installation
3. If persists: download https://dl.google.com/chat/remote_desktop/wfh-chrome-remote-desktop-host.exe

### AnyDesk (fallback)
1. Download from https://anydesk.com/ru/downloads/windows
2. Set up unattended access with permanent password
3. ⚠️ Cannot connect FROM headless Linux server — AnyDesk needs GUI
4. Agent must guide user verbally through installation steps

### Important
- Never re-propose a rejected solution (e.g. Google Assistant after user said no)
- Russia-based users may need VPN for Google services (Chrome Remote Desktop, BotFather)
- User's voice companion app (G Vox) connects to EU-hosted server without VPN
