# Session 2026-06-12 — Deployment Fixes: JS Not Loading, Nginx 403

## Problem: Blank Page (Only Logo Visible)

User opened `https://app.spbstairs.info` on mobile (Android Chrome/Telegram WebView). The landing page showed the logo "🪜 Лестницы / Маркетплейс заказов" but NO role-selection buttons appeared below it.

### Root Cause

The `index.html` loaded `core-data.js` as a separate `<script src="core-data.js">` file. On desktop curl/Chrome this worked fine, but on the mobile device the .js file failed to load silently.

**Why it failed:**
- Nginx in alpine container was the only test environment. Desktop browsers are more lenient with MIME types and CORS.
- Mobile browsers and Telegram WebViews may refuse to execute `text/plain` or incorrectly-MIME-typed scripts.
- The browser continued rendering HTML/CSS (logo was visible) but the JS that renders buttons from data arrays never executed.

### Fix: Inline All JS Into HTML

Combined `core-data.js` (22KB data layer) and `index.js` (20KB logic layer) into a single HTML file with inline `<script>` tags before `</body>`:

```html
<script>/* core-data.js content */</script>
<script>/* index.js content */</script>
```

Result: single ~47KB file. Works because:
- No separate HTTP request for .js files
- No MIME type negotiation
- No async loading order issues

### Trade-off
- Inline is worse for caching (every page load re-downloads the JS)
- But for a prototype/early-stage CRM with only a handful of users, reliability > caching optimization

### Recommendation for future
- For production: keep separate .js files but add explicit `type="application/javascript"` + nginx `types { application/javascript js; }` + versioned URLs (`core-data.v1.js`)
- For mobile-first prototypes where the file is <50KB: inline everything into one HTML file

---

## Problem: Nginx 403 Forbidden After `docker cp`

After `docker cp`-ing the updated index.html into the running nginx:alpine container, the page returned **403 Forbidden** from nginx.

### Root Cause

Files created by `docker cp` inherit the **source file's permissions and ownership**. The source file (from `hermes` container mounted volume) had:
```
-rw------- 1 10000 10000 47596 index.html
```

nginx worker runs as `nobody` (UID 65534 on alpine). It cannot read a file that's:
- Owned by UID 10000
- Only readable by owner (600)

### Fix
```bash
docker exec stairs-crm chmod 644 /usr/share/nginx/html/index.html
```

### Prevention
When updating files in a running nginx container:
1. Always `chmod 644` after `docker cp`
2. Better: copy files to a host dir first, fix permissions there, then `docker build` a new image
3. Even better: use Dockerfile `COPY` (which respects umask but at least makes ownership predictable)

```dockerfile
FROM nginx:alpine
COPY --chown=nginx:nginx . /usr/share/nginx/html/
```

### Verification
```bash
# Check file permissions inside container
docker exec stairs-crm ls -la /usr/share/nginx/html/

# Verify from host via Caddy
curl -sk https://app.spbstairs.info | head -c 200

# Verify on direct port
curl -s http://localhost:8086/ | head -c 200
```

---

## Verification Checklist for CRM Deployment

After deploying a CRM update:

1. **Curl from inside container:** `docker exec stairs-crm cat /usr/share/nginx/html/index.html | head -c 200`
2. **Curl on direct port:** `curl -s http://localhost:8086/ | head -c 200` — should return `<!DOCTYPE html>`
3. **Curl via Caddy:** `curl -sk https://app.spbstairs.info | wc -c` — should be 47KB+, not 153 bytes (403 page)
4. **Check index.html is served:** not 50x.html fallback
5. **Check no 403 due to permissions:** `docker exec stairs-crm ls -la /usr/share/nginx/html/index.html` should show `-rw-r--r--`
6. **Mobile test:** open on actual phone in browser + Telegram WebView
