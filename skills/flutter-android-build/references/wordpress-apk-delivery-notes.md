# WordPress APK Delivery — Practical Notes

## Why .apk direct upload fails

WordPress (any version) blocks `.apk` via multiple layers:

1. **Extension check in `wp_check_filetype()`** — `.apk` is not in `$ext2type` map. Returns `ext`/`type` as empty → `wp_handle_upload()` returns error.
2. **MIME type override doesn't help** — `application/vnd.android.package-archive` or `application/octet-stream` or `application/zip` with `.apk` extension → all blocked.
3. **File header inspection** — WordPress also uses `finfo_file()` which detects APK as `application/zip` content, but the extension check still fails first.
4. **XML-RPC same check** — `wp.uploadFile` calls the same `wp_handle_upload()` internally.

## Working pipeline: upload as .zip, serve as .apk

### Step 1: Upload APK via XML-RPC as `.zip`

```python
import base64, urllib.request, re

with open('app-release.apk', 'rb') as f:
    data = f.read()

xml = f'''<?xml version="1.0"?>
<methodCall>
  <methodName>wp.uploadFile</methodName>
  <params>
    <param><value><int>1</int></value></param>
    <param><value><string>admin</string></value></param>
    <param><value><string>{password}</string></value></param>
    <param><value><struct>
      <member><name>name</name><value><string>AppName-vX.Y.Z.zip</string></value></member>
      <member><name>type</name><value><string>application/zip</string></value></member>
      <member><name>bits</name><value><base64>{base64.b64encode(data).decode()}</base64></value></member>
      <member><name>overwrite</name><value><boolean>1</boolean></value></member>
    </struct></value></param>
  </params>
</methodCall>'''

req = urllib.request.Request('https://domain.com/xmlrpc.php', data=xml.encode(),
    headers={'Content-Type': 'text/xml'})
resp = urllib.request.urlopen(req, timeout=180)
result = resp.read().decode()
```

**Known issue:** WordPress adds `-1` suffix if filename is a duplicate: `App-v1.0.zip` → `App-v1.0-1.zip`

**Timeout:** 57 MB upload takes ~18 seconds with XML-RPC + base64 on a standard VPS.

### Step 2: User interacts with the file

- User opens `https://domain.com/wp-content/uploads/2026/06/AppName-vX.Y.Z-1.zip` on phone browser
- Downloads 57 MB `.zip` file
- Opens file manager → renames `.zip` → `.apk`
- Taps `.apk` → Android Package Installer opens → installs

### Step 3: What DOES NOT work (wasted time)

| Attempt | Result | Why |
|---------|--------|-----|
| `sudo cp .apk` into `wp-content/uploads/YYYY/MM/` | 404 | WP attachment is not in DB, WP RewriteEngine intercepts |
| `location /apk/` in nginx + `sudo cp` to `/var/www/apk/` | 404 on HTTPS | Caddy (external reverse proxy) intercepts port 80, redirects to HTTPS with self-signed cert → browser blocks |
| Port 8084 nginx server | Refused | Host provider blocks all ports >1024 externally |
| `wp.editPost` to change `guid` from `.zip` to `.apk` | Silent failure | WordPress treats `guid` as read-only for attachments; REST API ignores the change |
| `wp.deletePost` + re-upload as `.apk` | 500 | Same MIME-type extension check |
| WP REST API `/wp/v2/media` | 401 `rest_cannot_create` | Nonce-based auth for REST, not cookie-based |
| Upload as `.data` or `.bin` | 500 | WP checks actual file header, not just extension |

## The only real solution

Accept `.zip` → `.apk` rename as inherent cost of WordPress delivery. It's one step for the user. There is no way to get a raw `.apk` through WordPress without modifying WordPress core files (not worth it) or using a different hosting approach entirely (e.g. GitHub Releases, nginx from a separate domain, object storage with presigned URLs).

### If WP-Admin access is available

The wp-admin Media uploader (browser-based) adds `.apk` to the allowed mime types via WordPress filter. But this requires a custom plugin or theme functions.php edit — not accessible via API-only access.

## History

Session 2026-06-07: Tried ~8 different approaches to upload .apk to gptconnect.tw1.ru. All failed except .zip with XML-RPC. User accepted .zip → .apk rename. APK: HermesVoice-v5.3.0-full (57.4 MB).
