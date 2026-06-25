---
name: static-content-serving
description: Serve static web content (HTML, CSS, JS, images) on the server via the host's Caddy reverse proxy, making it publicly accessible through a URL on a dedicated port or subdomain. Covers finding existing content, configuring Caddy, verifying accessibility, and debugging "link doesn't work" reports.
category: devops
---

# Static Content Serving via Host Caddy

Serve static web pages/sites on the server by configuring the host's Caddy reverse proxy. This applies whenever the user asks "сделай сайт доступным", "выдай на порт", "подними сайт", "дай ссылку", or already has a static HTML file/directory to share.

## Environment Context

- **Hermes runs in a Docker container WITHOUT host port mappings** — any service started inside the container on any port is INVISIBLE from outside. All web serving must go through the **host's Caddy** (v2.11.3, config at `/etc/caddy/Caddyfile`).
- **Host Caddy is the gateway** — it handles all incoming HTTP(S) traffic and can serve static files directly via `file_server` directives.

## Approach

1. **Find the content** — locate HTML files on the filesystem
2. **Check existing Caddy config FIRST** — the host may already serve the content
3. **Configure or add** — add a Caddyfile directive and reload
4. **Verify** — test from multiple angles (internal curl, host curl, external sandbox browser)
5. **Debug if user says "link doesn't work"** — use multi-angle verification

## 🚨 ЖЕЛЕЗНОЕ ПРАВИЛО: ПРОВЕРЬ ССЫЛКУ ПЕРЕД ОТПРАВКОЙ

**Никогда не отправляй пользователю ссылку, не проверив что она реально открывается и показывает контент.**

Обязательный протокол перед каждой отправкой URL:

```
1. browser_navigate(URL)          ← открыть как пользователь (не curl!)
2. browser_snapshot()             ← страница содержит контент? (не пустая, не 404, не заглушка)
3. browser_console()              ← нет JS-ошибок? нет 404 на ресурсы?
4. browser_vision()               ← скриншот: всё ли рендерится?
```

Если хоть один пункт FAIL — ссылка НЕ отправляется. Исправить, проверить снова, только потом давать.

**Последствия нарушения:** пользователь видит битую/пустую страницу → потеря доверия → «ты не доделал работу, ты тратишь наше время».

## Editing Existing Sites (SSH Workflow)

When an existing deployed site needs CSS/HTML fixes, use the SSH-to-host workflow:

### Read the file
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "cat -n /var/www/<sitename>/index.html"
```

### Edit via sed inline
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "sed -i 's/OLD_TEXT/NEW_TEXT/' /var/www/<sitename>/index.html"
```

### Or copy a Python script to the host and run it
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "cat > /tmp/fix.py << 'PYEOF'
# Python code here
PYEOF
python3 /tmp/fix.py"
```

### ⚠️ Always verify after edit
```bash
# 1. Check the file is still valid (no corruption from sed)
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "head -5 /var/www/<sitename>/index.html"

# 2. Check HTTP response
curl -sI http://91.132.57.16:<PORT>/

# 3. Browser check (mandatory)
browser_navigate(url)
browser_console()
```

### Common editing scenarios
- **Adding CSS rules** — insert after the `<style>` tag using sed or Python
- **Fixing broken CSS** — replace specific selectors using Python `str.replace()`
- **Updating image URLs** — replace src attributes in HTML
- **Changing meta tags** — edit <head> content

## Steps

### 1. Find Existing Content
Search common locations:
- Container filesystem: `find /opt/data -name "*.html" -type f 2>/dev/null`
- Host filesystem (via SSH): `find /var/www -name "*.html" -type f 2>/dev/null`
- The content may already live at `/var/www/<sitename>/` on the host

### 2. Check Host Caddy Configuration
Before adding anything new:
```
ssh root@172.17.0.1 "cat /etc/caddy/Caddyfile"
```
Look for existing directives that already serve the content. Common patterns:
```
http://:PORT {
    root * /var/www/DIRNAME
    file_server
}

sitename.91.132.57.16.nip.io {
    tls internal
    root * /var/www/sitename
    file_server
}

sitename.domain.ru {
    root * /var/www/sitename
    file_server
}
```
If the content is already served, just give the user the existing URL.

### 3. Add or Create Caddy Directive
**If content is on the host** (most common case), add to Caddyfile.

Two patterns for making it accessible:

**Pattern A: Port-based (non-standard port)**
```
http://:8086 {
    root * /var/www/sitename
    file_server
}
```
URL: `http://91.132.57.16:8086/` — works but some ISPs block non-standard ports.

**Pattern B: nip.io subdomain on port 80 (preferred for preview)**
```
http://sitename.91.132.57.16.nip.io {
    root * /var/www/sitename
    file_server
}
```
URL: `http://sitename.91.132.57.16.nip.io/` — port 80 always works. HTTP-only avoids TLS issues (no self-signed cert warnings, no Let's Encrypt failures). Use this for development/preview/demo. Note the `http://` prefix — without it Caddy tries HTTPS and fails on nip.io domains.

**If content is only inside the container**, copy it to the host. Two approaches:

**Option A — ssh pipe (simpler, avoids permission issues):**
```bash
cat /opt/data/path/to/index.html | ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "mkdir -p /var/www/sitename && cat > /var/www/sitename/index.html"
```
✅ Permissions inherited from mkdir (644/755). No chmod needed.
⚠️ Overwrites file — use for initial copy.

**Option B — scp + chmod (traditional):**
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "mkdir -p /var/www/sitename"
scp -i /opt/data/home/.ssh/id_ed25519 /opt/data/path/to/index.html root@172.17.0.1:/var/www/sitename/index.html
```
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "mkdir -p /var/www/sitename"
scp -i /opt/data/home/.ssh/id_ed25519 /opt/data/path/to/index.html root@172.17.0.1:/var/www/sitename/index.html

# ⚠️ Fix permissions — Caddy runs as non-root user, files copied via scp as root
# will be -rw------- (600) which Caddy can't read. Always chmod after copy:
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "chmod -R 644 /var/www/sitename/*"
```
Then add the Caddyfile directive.

### 4. Reload Caddy
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "caddy reload --config /etc/caddy/Caddyfile"
```

**Note:** `caddy validate` or `caddy reload` may warn about unformatted Caddyfile. Run `caddy fmt --overwrite` on the host to fix:
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "caddy fmt --overwrite /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile"
```
This is cosmetic only — the config works either way. But fmt keeps the file clean for manual edits.

### 5. Verify Accessibility (3-angle test)
```
# Angle 1: from container → host (through Docker NAT)
curl -sI http://91.132.57.16:PORT/

# Angle 2: from host directly
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "curl -sI http://localhost:PORT/"

# Angle 3: from external browser (sandbox)
browser_navigate(url="http://91.132.57.16:PORT/")
```

## Debugging "Link Doesn't Work"

When a user reports a link doesn't load:

1. **Verify from inside the container** — `curl -sI http://91.132.57.16:PORT/`
   - If 200 OK → the host is serving it correctly. Issue is external.
2. **Check the host directly** — SSH and curl localhost on the port
3. **Check firewalls** — `nft list ruleset` for blocking rules
4. **Check Docker port mappings** — `docker ps --format 'table {{.Names}}\t{{.Ports}}'` — if container has no port mappings, internal services are invisible
5. **Check Caddy logs** — `journalctl -u caddy --no-pager -n 50 | grep -i 'error\|ERR'`
6. **External verification** — use sandbox browser to test from outside the server
7. **Take a screenshot** — `browser_vision()` to show the user it works

### Common Failures

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| curl from container → host: 200 OK, but user says broken | Browser/network/ISP blocking non-standard port | Use port 80 with nip.io subdomain instead, or send MEDIA file |
| Port already in use | Caddy on host already using it | Use a different port or check Caddyfile for existing directives |
| TLS errors | Caddy tries Let's Encrypt with `your-email@example.com` (forbidden domain) | Use `tls internal` for nip.io subdomains, or fix email to a real one |
| Connection refused from host | Caddy not reloaded, or port not configured | Check `ss -tlnp \| grep PORT` and Caddyfile |
| Empty page (Content-Length: 0) | Proxy target down, or wrong root directory | Check `root * /var/www/DIRNAME` matches actual files |

## Pitfalls

- **Docker container has NO port mappings** — never start a web server inside the container expecting external access. All traffic must go through the host's Caddy.
- **Caddy TLS with fake email** — `email your-email@example.com` causes Let's Encrypt "forbidden domain" errors. All TLS operations fail. Use `tls internal` for internal/nip.io domains, or fix the email.
- **nftables DNAT can intercept ports** — Docker Swarm may have installed DNAT rules that hijack traffic on certain ports. Check `nft list ruleset` before assuming a port behaves normally.
- **HTTP-only on non-standard ports** — browsers may warn or block HTTP on ports other than 80. Use direct `http://IP:PORT/` links. Avoid subdomains with `tls internal` (self-signed certs trigger warnings).
- **curl inside container hits host, not container** — `curl http://91.132.57.16:PORT/` from inside the container goes through Docker NAT to the HOST's port. It tests the host, not any service running inside the container.
- **No browser screenshots** — if the browser sandbox can load the site, it's accessible from the open internet. If the user still can't open it, the issue is on their end (ISP, VPN, browser settings).
- **File permissions after scp to host** — files copied from container via `scp` as root get `-rw-------` (600) permissions. Caddy runs as a non-root user and will return 404 even though the file exists. Always run `chmod -R 644 /var/www/sitename/*` on the host after copying.
- **HTTP-only nip.io needs `http://` prefix** — without it Caddy auto-redirects to HTTPS, which fails on nip.io domains (Let's Encrypt can't issue certs for wildcard nip.io). Always write `http://sitename.91.132.57.16.nip.io { ... }` with the explicit scheme.
- **browser_vision may be unavailable** — the auxiliary vision model (Gemini/Ollama) can fail due to missing API keys, quota exhaustion, or model 404s. When `browser_vision` fails but `browser_navigate` succeeds, share the screenshot file directly via `MEDIA:<screenshot_path>` — the user can still see it in Telegram.

## References

See `references/sablino-site-2026-06-24.md` for a worked example of finding and verifying a static site served on port 8086.
