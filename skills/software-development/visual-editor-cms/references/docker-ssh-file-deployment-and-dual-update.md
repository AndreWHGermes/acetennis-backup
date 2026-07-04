# Docker SSH File Deployment + Dual Update Pattern

## Deploying files to a PHP container via SSH

When you have SSH access to the Docker host but no direct filesystem access to the container:

```bash
# Single file upload (cat pipe)
cat local_file.js | ssh user@host "docker exec -i container_name tee /var/www/html/js/target.js > /dev/null"

# Verify
ssh user@host "docker exec container_name wc -c /var/www/html/js/target.js"
ssh user@host "docker exec container_name head -3 /var/www/html/js/target.js"

# Read file from container
ssh user@host "docker exec container_name cat /var/www/html/config.php"
```

### SSH config trick

When inside a Docker container that has SSH but can't resolve the hostname, use the Docker gateway IP (`172.17.0.1` by default):

```
# ~/.ssh/config on the agent container
Host docker-host
    HostName 172.17.0.1
    User root
    IdentityFile ~/.ssh/id_rsa
    StrictHostKeyChecking accept-new
```

### Never use `terminal()` to `cat` files > 50KB

`terminal()` truncates output at ~50KB with `[OUTPUT TRUNCATED...]` marker. If this marker lands inside a JS/PHP file during copy, it breaks syntax.

**Fix: use `base64` for files > 40KB:**

```bash
# Read
ssh host "docker exec container base64 /path/to/file" | base64 -d > local_copy

# Write
base64 -w0 local_file | ssh host "docker exec -i container sh -c 'base64 -d > /path/to/file'"
```

## Dual-update pattern: adding a new block type

When adding a new block type to the page builder, you MUST update TWO files:

### 1. `/js/editor.js` — Editor engine (rendering + drag-and-drop)

- Add the type to `CONTAINER_TYPES` or `LEAF_TYPES`
- Add rendering in `renderContainerBlock()` or `renderLeafBlock()`
- Add creation defaults in `createBlock(type)`
- Add property fields in `showBlockProperties()`
- Add widget item to the palette (or rely on PHP's `BLOCKS` const)

### 2. `/var/www/html/config.php` — PHP config + public site rendering

- `BLOCKS` constant: add the type definition (label, icon, fields)
- `render_block()` function: add `case 'newtype':` HTML rendering
- PHP lint: always run `php -l config.php` before deploying

### Workflow

```bash
# 1. Edit editor.js locally
vim editor_rewrite.js  # or generate via Python

# 2. Upload editor.js
cat editor_rewrite.js | ssh -i ~/.ssh/id_rsa root@172.17.0.1 \
  "docker exec -i builder tee /var/www/html/js/editor.js > /dev/null"

# 3. Edit config.php — use Python to make precise changes
python3 << 'PYEOF'
# Read original
import subprocess
r = subprocess.run(["ssh", "-i", "~/.ssh/id_rsa", "root@172.17.0.1",
    "docker exec builder cat /var/www/html/config.php"],
    capture_output=True, text=True)
content = r.stdout

# Make your changes (string replace, regex, etc.)
# content = content.replace(...)

# Write to temp file
with open('/tmp/config_new.php', 'w') as f:
    f.write(content)

# Upload & lint
r2 = subprocess.run(["cat", "/tmp/config_new.php"], capture_output=True)
r3 = subprocess.run(["ssh", "-i", "~/.ssh/id_rsa", "root@172.17.0.1",
    "docker exec -i builder sh -c 'cat > /tmp/config_test.php && php -l /tmp/config_test.php'"],
    input=r2.stdout, capture_output=True, text=True)
print(r3.stdout)

# If lint OK, deploy
if 'No syntax errors' in r3.stdout:
    subprocess.run(["ssh", "-i", "~/.ssh/id_rsa", "root@172.17.0.1",
        "docker exec -i builder sh -c 'cat > /var/www/html/config.php'"],
        input=r2.stdout)
    print("Deployed!")
PYEOF

# 4. Verify
curl -sL "http://91.132.57.16:8094/editor/?page=index" | grep -oP 'data-type="\w+"'
```

## PHP pitfalls when editing config.php

### sed is dangerous for PHP multi-line inserts

sed's `a\` (append) with `\n` for newlines often breaks PHP array syntax. The inserted `'key' =>` inside `[...]` causes parse errors. **Always use Python or a dedicated PHP script instead.**

### The `json_encode` slash trap

PHP's `json_encode()` escapes `/` → `\/` by default. This prevents XSS via `</script>` injection in page data:

```html
<!-- What gets rendered: -->
<script>const PAGE_DATA = {"content":"<\/script><script>alert(1)<\/script>"};</script>
<!-- HTML parser sees <\/script> — NOT </script> — so no breakout -->
```

**This is a FEATURE, not a bug** — it prevents injection attacks through page content. Don't try to bypass it with `JSON_UNESCAPED_SLASHES` in the page builder context.

### Single vs double quotes in PHP + JS mixed files

When embedding JavaScript in PHP files (outside `<?php` tags):

- In JS template literals (`` `...` ``): `"` does NOT need escaping
- In PHP double-quoted strings: `'` does NOT need escaping
- `\\'` in PHP double-quoted strings is `\<literal single quote>` — NOT an escape sequence

See `cms-dev-rules` skill for the detailed "Грабля 7" about PHP escaping.
