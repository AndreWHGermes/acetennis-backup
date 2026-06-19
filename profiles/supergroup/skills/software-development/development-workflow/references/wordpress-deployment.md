# WordPress Deployment Reference

> Covers: page creation via REST API, PHP backend placement, file upload quirks
> Environment: gptconnect.tw1.ru (Timeweb.ru, shared hosting)

## REST API Authentication Flow

WordPress REST API requires **two** auth factors:

1. **Login cookie** — `wordpress_logged_in_<hash>` (from wp-login.php POST)
2. **X-WP-Nonce header** — generated per-session via admin-ajax.php

### Full auth flow (curl)

```bash
# Step 1: Login and save cookies
curl -s -c /tmp/wp-cookies.txt \
  -X POST "https://gptconnect.tw1.ru/wp-login.php" \
  -d "log=admin&pwd=PASSWORD&wp-submit=Log+In&testcookie=1"

# Step 2: Get nonce
NONCE=$(curl -s -b /tmp/wp-cookies.txt \
  "https://gptconnect.tw1.ru/wp-admin/admin-ajax.php?action=rest-nonce")

# Step 3: Use both factors in REST API
curl -s -b /tmp/wp-cookies.txt \
  -X POST "https://gptconnect.tw1.ru/wp-json/wp/v2/pages" \
  -H "Content-Type: application/json" \
  -H "X-WP-Nonce: $NONCE" \
  -d '{"title":"My Page","content":"<p>Hello</p>","status":"publish","slug":"my-page"}'
```

### Python version (for use in scripts)

```python
import requests, http.cookiejar

# Load cookies from file
cj = http.cookiejar.MozillaCookieJar('/tmp/wp-cookies.txt')
cj.load(ignore_expires=True, ignore_discard=True)

# Get nonce
nonce = requests.get(
    'https://gptconnect.tw1.ru/wp-admin/admin-ajax.php?action=rest-nonce',
    cookies=cj
).text

# REST API call
r = requests.post(
    'https://gptconnect.tw1.ru/wp-json/wp/v2/pages',
    cookies=cj,
    headers={'X-WP-Nonce': nonce, 'Content-Type': 'application/json'},
    json={'title': 'Page', 'content': '<html>...', 'slug': 'my-page', 'status': 'publish'}
)
```

## Page vs HTML File

**WordPress pages** (REST API):
- Pros: editable in admin, has URL slug (e.g. /voice/), supports WP theme
- Cons: WordPress wraps content in theme header/footer, adds CSS/JS

**Static HTML files** (nginx direct):
- Pros: full control, no theme wrappers, faster
- Cons: need server file access (outside Docker on host)
- For Docker containers without nginx: use WP page method

**Recommendation:** Use WP page + full HTML content for landing pages. The theme wrapping is acceptable for download pages.

## PHP Backend Placement

| Location | Survives WP update? | Nginx accessible? | Notes |
|---|---|---|---|
| `/var/www/html/voice/api/` | ✅ Yes (outside wp-content) | ✅ Direct | Needs root Docker access |
| `/wp-content/uploads/voice-api/` | ✅ Yes | ⬜ Behind WP rewrite | Use PHP router, not direct URL |
| Custom upload directory | ✅ Yes | ⬜ Depends | Timeweb supports custom dirs |

## File Upload Quirks

| Extension | WordPress behaviour | Workaround |
|---|---|---|
| `.apk` | 🚫 Blocked by REST API | Upload as `.zip`, user renames on phone (⚠️ User hates this workflow — avoid if possible) |
| `.json` | 🚫 Blocked by nginx/WP | Serve via PHP: `header('Content-Type: application/json')` |
| `.js` | ⬜ base64-encoded by WP | App must `base64_decode()` |
| `.html` | ✅ Uploads as media item | Use REST API page creation instead |
| `.zip` | ✅ Uploads as media | Use for APK distribution |
| `.wav`, `.ogg` | ✅ Upload | Use for voice samples |

## PHP Router Pattern

```php
<?php
// index.php — single entry point for /voice/api/*
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');

$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$method = $_SERVER['REQUEST_METHOD'];

switch (true) {
    case $path === '/voice/api/ping' && $method === 'GET':
        handle_ping();
        break;
    case $path === '/voice/api/status' && $method === 'GET':
        handle_status();
        break;
    case $path === '/voice/api/send' && $method === 'POST':
        handle_send();
        break;
    default:
        http_response_code(404);
        echo json_encode(['ok' => false, 'error' => 'Not found']);
}
```
