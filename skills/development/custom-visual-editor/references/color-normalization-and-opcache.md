# Color normalization & Docker OPcache pitfalls

## `<input type="color">` requires 6-digit hex

**Симптом:** Console warning: `The specified value "#333" does not conform to the required format. The format is "#rrggbb" where rr, gg, bb are two-digit hexadecimal numbers.`

**Причина:** HTML5 `<input type="color">` accepts ONLY `#RRGGBB` (6-digit hex). 3-digit shorthand (`#333`) is valid in CSS but NOT in the color input element.

**Fix — normalizeColor helper:**

```js
normalizeColor(val) {
    if (!val) return '#000000';
    // 3-digit hex → 6-digit (e.g. #333 → #333333)
    if (/^#[0-9a-fA-F]{3}$/.test(val)) {
        return '#' + val[1] + val[1] + val[2] + val[2] + val[3] + val[3];
    }
    // Named colors or invalid → default
    if (!/^#[0-9a-fA-F]{6}$/.test(val)) {
        return '#000000';
    }
    return val;
}
```

Usage:
```js
// Template literal for color input
`<input type="color" value="${editor.normalizeColor(style.color || '#333333')}" ...>`
```

**Prevention:** Always use `normalizeColor()` when rendering color input values. Ensure the default value is always 6-digit (`#333333` not `#333`, `#ffffff` not `#fff`).

---

## Docker volume caching — file changes don't reflect immediately

**Симптом:** You edit a file on the host filesystem (e.g. `/opt/data/cms-php/editor.html`). On disk the file shows the correct size and changes. But the Apache-served version is the old one — same URL, different byte count.

### Root causes (check in order):

| Cause | Symptom | Fix |
|---|---|---|
| **PHP OPcache** | PHP-processed files (`require` via index.php) serve old bytecode | `touch` the file to update mtime, wait 2s (opcache.revalidate_freq), or call `opcache_reset()` |
| **Docker volume delegation** | Bind mount with `:delegated` or `:cached` mode delays writes from host to container | Wait up to 30s, or restart the container |
| **Docker filesystem snapshot** | Container started before edits, volume hasn't synced | Restart container: `docker restart <name>` |
| **Docker not accessible** | No docker socket available from agent container | Need user to restart container, or use SCP to write files directly |

### Diagnosis

```bash
# Compare file size on disk vs served:
echo "Disk: $(stat -c%s /opt/data/cms-php/editor.html)"
echo "Served: $(curl -s http://host:port/editor | wc -c)"

# If sizes differ → container has cached old version
# Also check if changes are present:
curl -s http://host:port/editor | grep -c 'unique-change-string'
```

### Prevention

After editing files that are served by a Dockerized Apache, always verify the change is reflected:

```bash
# 1. Check or reset OPcache
curl -s http://host:port/ocreset.php   # if you can create an opcache-reset endpoint
# or
touch /opt/data/project/file.html && sleep 2  # update mtime, wait for revalidation

# 2. Verify via curl
curl -s http://host:port/editor | grep -c 'expected-new-code'

# 3. If still not reflected → container restart needed
# Ask user: "Can you restart the Docker container so the changes take effect?"
```
