---
title: WordPress Docker
name: wordpress-docker
description: Manage WordPress running in Docker — deploy plugins, fix permissions, update core, and handle common pitfalls like Splide integration.
tags: [wordpress, docker, wp, permissions, deployment, splide]
version: 1.0.0
---

# WordPress Docker Management

Administer a WordPress site running in a Docker container (e.g. `wordpress:6.7` with MariaDB).

## Files and Permissions

**Cardinal rule:** WordPress runs as `www-data:www-data` inside the container. Any file copied into the container via `docker cp` or created by root (`apt`, `docker exec as root`) will have wrong ownership and cause 500 errors, broken uploads, and failed updates.

### After any file operation — apply these three:

```bash
# Inside the container (docker exec)
chown -R www-data:www-data /var/www/html
find /var/www/html -type f -exec chmod 644 {} \;
find /var/www/html -type d -exec chmod 755 {} \;
```

### Critical directories that commonly break:

| Directory | Why it breaks | Fix |
|---|---|---|
| `wp-content/uploads/` | Root-owned → uploads fail | `chown -R www-data uploads` |
| `wp-content/upgrade/` | Root-owned → updates fail | `chown -R www-data upgrade` |
| `wp-content/languages/` | Root-owned → translation updates fail | `chown -R www-data languages` |
| Plugin files (`render.php`, `*.js`) | 600 permissions → 500 error | `chmod 644` + `chown www-data` |

### Copying plugin files into container:

```bash
# 1. Copy to host
scp local/file root@host:/tmp/

# 2. Copy into container
docker cp /tmp/file wp-demo:/var/www/html/wp-content/plugins/bm-blocks/blocks/slider/

# 3. Fix ownership
docker exec wp-demo chown www-data:www-data /var/www/html/.../file
docker exec wp-demo chmod 644 /var/www/html/.../file
```

## WordPress Container Setup

- Container: `wp-demo` (port 8095 → 80, image `wordpress:6.7`)
- DB: `wp-db` (image `mariadb:11`)
- SSH to host: `ssh -i ~/.ssh/id_ed25519 root@172.17.0.1`
- Admin: `http://host:8095/wp-admin/`

## WP-CLI (inside container)

```bash
docker exec wp-demo wp plugin list --status=active
docker exec wp-demo wp post update <ID> --post_content='...'
```

## Block Plugin Structure (bm-blocks)

The custom plugin `bm-blocks` lives at `/opt/data/bm-blocks/` (Hermes container, dev copy) and is deployed into `wp-demo` container at `/var/www/html/wp-content/plugins/bm-blocks/`.

Block architecture:
- `block.json` — block definition
- `render.php` — server-side rendering (dynamic blocks)
- `edit.js` — Gutenberg editor UI (compiled from `src/`)
- `slider-init.js` — frontend JS for Splide

## Known Pitfalls

### Splide v4.1.4 integration

When using Splide inside a custom Gutenberg block:

1. **Splide reads `data-splide-options` internally** — it will try to `JSON.parse` the attribute during `new Splide(el)`. If the attribute has HTML entities (`&quot;`) or other encoding, Splide may fail with `[splide] Invalid JSON`.

   **Fix:** Use a custom attribute name (e.g. `data-bm-slider`) that Splide doesn't touch. Parse it yourself and pass as the second argument to `new Splide(el, options)`.

2. **Splide requires class `splide` on the root element** — without it, Elements.setup() fails with `"A track/list element is missing"`, even though `splide__track` and `splide__list` exist in the DOM. The internal `query` function fails when the root lacks the `splide` class.

   **Fix:** Add `'class' => 'splide'` to `get_block_wrapper_attributes()` in `render.php`:
   ```php
   $wrapper_attr = get_block_wrapper_attributes([
       'class' => 'splide'
   ]);
   ```

3. **CDN loading order** — Splide CSS/JS must load before `slider-init.js`. Use `wp_enqueue_script` with dependency `['splide']` on the init script.

### WordPress critical error (500) after file changes

If a freshly-edited `render.php` causes 500:
1. Most likely cause: file permissions (600/root) — `chown www-data + chmod 644`
2. Second: PHP syntax error — `docker exec wp-demo php -l path/to/file.php`
3. Third: corrupted `wp-config.php` from botched SSH echo/sed commands — `docker exec wp-demo php -l /var/www/html/wp-config.php` catches syntax errors
4. Apache stderr (may hang/block — fallback only): `docker exec wp-demo sh -c 'cat /proc/1/fd/2 2>/dev/null | tail -5'`

### ⚠️ wp-config.php corruption risk

When adding debug constants to `wp-config.php` via SSH, shell escaping (`\'` or `\\'`) easily produces literal backslashes in the file:

```bash
# ❌ WRONG — produces literal \' in the file
ssh host 'docker exec wp-demo sh -c "echo \"define(\\\'WP_DEBUG\\\', true);\" >> wp-config.php"'

# ✅ RIGHT — use heredoc or printf with proper quoting
ssh host 'docker exec -i wp-demo sh -c "cat >> /var/www/html/wp-config.php" << '"'"'EOF'"'"'
define("WP_DEBUG", true);
EOF'
```

Symptom: PHP parse error `unexpected token "\"`, fixing requires `sed -i '$d'` to remove the last corrupted line.

## References

- `references/splide-bm-blocks.md` — detailed Splide integration notes for BM Blocks plugin
