# Nginx Compression Tuning

## When to use

When investigating why bandwidth/traffic costs aren't going down despite compression being "enabled", or when a user asks about gzip/Brotli savings on an nginx reverse proxy.

## SSH to Host and Check Current State

```bash
# Basic check — is gzip on, what types are enabled?
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "grep -r -i 'gzip\|brotli' /etc/nginx/ 2>/dev/null | head -30"

# Check if Brotli module is compiled in
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "nginx -V 2>&1 | grep -i brotli"

# Full nginx config
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "cat /etc/nginx/nginx.conf"

# All sites-enabled configs
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "for f in /etc/nginx/sites-enabled/*; do echo '--- \$f ---'; cat \"\$f\"; done"
```

## Test Actual Compression

```bash
# Check if server returns gzip for HTML
curl -sI -H 'Accept-Encoding: gzip, deflate, br' http://91.132.57.16/path/ \
  | grep -i -E 'content-encoding|content-type|content-length'

# Compare file sizes with and without compression
echo "WITH gzip:"
curl -s -o /dev/null -w 'size: %{size_download} bytes\n' \
  -H 'Accept-Encoding: gzip' http://91.132.57.16/path/
echo "WITHOUT gzip:"
curl -s -o /dev/null -w 'size: %{size_download} bytes\n' \
  http://91.132.57.16/path/
```

## Common Problems

| Problem | Symptom | Fix |
|---------|---------|-----|
| `gzip_types` commented out | Only `text/html` compressed | Uncomment and list all types (CSS, JS, JSON, SVG, XML, fonts) |
| `gzip_proxied` off | Responses from upstream services (FastAPI, PHP) NOT re-compressed by nginx | Add `gzip_proxied any;` |
| `gzip_comp_level` default (1) | Weak compression | Set to 3-6 (3 is fast, 6 is smaller) |
| `gzip_vary` off | CDN/browser may cache uncompressed version | Add `gzip_vary on;` |
| No Brotli module | No Brotli support at all | Build nginx with Brotli module or install `nginx-extras` (Debian) |
| Upstream sends pre-compressed content | nginx may compress again or not compress at all | `gzip_proxied any;` forces re-compression; `proxy_set_header Accept-Encoding "";` strips upstream encoding |

## Recommended Configuration

Add/replace in `http {}` block of `/etc/nginx/nginx.conf`:

```nginx
gzip on;
gzip_vary on;
gzip_proxied any;
gzip_comp_level 6;
gzip_types
  text/plain
  text/css
  text/javascript
  application/json
  application/javascript
  application/x-javascript
  text/xml
  application/xml
  application/xml+rss
  image/svg+xml
  font/woff
  font/woff2
  application/vnd.ms-fontobject;
gzip_min_length 256;
```

## Apply

```bash
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "nginx -t && nginx -s reload"
```

## Checking Upstream Self-Compression

If the upstream server (Apache, PHP-FPM, FastAPI) compresses content before nginx sees it, nginx may not re-compress it:

```bash
# Check if upstream Apache has mod_deflate
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php apache2ctl -M 2>/dev/null | grep -i deflate"

# Hit upstream directly (bypass nginx) to check its headers
curl -sI -H 'Accept-Encoding: gzip' http://127.0.0.1:8093/ \
  | grep -i -E 'content-encoding|content-type'
```

If the upstream already gzips, nginx can either:
- **Pass through** (let upstream compression reach the client) — default
- **Re-compress** (strip upstream encoding, let nginx compress) — `proxy_set_header Accept-Encoding "";`
