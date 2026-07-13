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
- SSH to host: `ssh root@91.132.57.16`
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

## ⚠️ WordPress critical error (500) after file changes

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

## Clean Reinstall (full wipe + fresh WordPress)

When the user asks to "переустановить WordPress с нуля" or "очистить всё": drop ALL database tables, reinstall core, activate theme + plugins, set permalinks.

### ⚠️ No mysql CLI in container

The `wp db` commands (`wp db reset`, `wp db query`) fail with `Error: Failed to get current SQL modes. Reason: /usr/bin/env: 'mysql': No such file or directory`. The container has no `mysql` binary.

### ✅ Solution: drop tables via PHP + $wpdb

Pipe a PHP script via SSH heredoc into the container's `php`:

```bash
ssh root@91.132.57.16 'docker exec -i wp-demo php' << 'PHPEOF'
<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;
$wpdb->query('SET FOREIGN_KEY_CHECKS = 0');
$tables = $wpdb->get_col('SHOW TABLES');
foreach ($tables as $t) {
    $wpdb->query("DROP TABLE IF EXISTS `$t`");
}
$wpdb->query('SET FOREIGN_KEY_CHECKS = 1');
echo "All tables dropped\n";
PHPEOF
```

### Clean install sequence

```bash
# 1. Drop all tables (see above)

# 2. Install WordPress fresh
ssh root@91.132.57.16 'docker exec wp-demo wp core install \
  --url=http://91.132.57.16:8095 \
  --title="Бизнес-Машина CMS" \
  --admin_user=admin --admin_password=admin \
  --admin_email=admin@example.com --allow-root'

# 3. Activate theme and plugins
ssh root@91.132.57.16 'docker exec wp-demo wp theme activate bm-theme --allow-root'
ssh root@91.132.57.16 'docker exec wp-demo wp plugin activate bm-blocks gblocks-block-modes webp-upload-converter --allow-root'

# 4. Delete default posts
ssh ... 'docker exec wp-demo wp post delete 1 --force --allow-root'   # Hello World!
ssh ... 'docker exec wp-demo wp post delete 2 --force --allow-root'   # Sample Page

# 5. Set permalinks
ssh ... 'docker exec wp-demo wp rewrite structure "/%postname%/" --allow-root'
ssh ... 'docker exec wp-demo wp rewrite flush --allow-root'
```

### Pitfalls

- **Tables auto-recreate on first DB access.** After dropping tables, PHP/WP-CLI may auto-create them again via `wp_load.php`. Run `wp core install` immediately — don't try to check `wp core is-installed` first.
- **SSH heredoc quotes.** PHP scripts with `$` variables in heredoc need `<< 'PHPEOF'` (single-quoted delimiter) to prevent shell expansion.
- **gblocks_block_modes table.** When dropping all tables, the custom `wp_gblocks_block_modes` table (GBM config) is also dropped. After reinstall, GBM modes need to be re-inserted via the plugin's admin UI or SQL.
- **Check siteurl after reinstall.** `wp core install` uses the `--url` param; verify with `wp option get siteurl`. If wrong, all CSS/JS URLs break.

## Deploying Theme/Plugin from User ZIP Archive

When the user sends ZIP files with their theme/plugins, deploy to the container via: SSH → scp → docker cp → extract → fix permissions → WP-CLI activate.

### End-to-end workflow (~8 tool calls)

**Step 1 — Inspect ZIP contents from Hermes container:**
```python
# Use Python zipfile to list contents (unzip may not be installed)
import zipfile
zf = zipfile.ZipFile('/path/to/archive.zip')
for info in zf.infolist():
    print(info.filename, info.file_size)
```

**Step 2 — Extract and create tarball:**
```bash
# Create a clean tarball with the right directory structure
cd /extract/path && tar czf /tmp/package-name.tar.gz correct-dir/
```

**Step 3 — Copy to host via scp, then into container via docker cp:**
```bash
scp -i ~/.ssh/id_ed25519 /tmp/package.tar.gz root@172.17.0.1:/tmp/
ssh root@91.132.57.16 'docker cp /tmp/package.tar.gz wp-demo:/tmp/'
```

**Step 4 — Extract inside container:**
```bash
# For themes:
docker exec wp-demo tar xzf /tmp/package.tar.gz -C /var/www/html/wp-content/themes/
# For plugins:
docker exec wp-demo tar xzf /tmp/package.tar.gz -C /var/www/html/wp-content/plugins/
# If archive has nested dir (e.g. "webp converter/webp-upload-converter.php"):
docker exec wp-demo mkdir -p /var/www/html/wp-content/plugins/target-dir
docker exec wp-demo tar xzf /tmp/package.tar.gz -C /var/www/html/wp-content/plugins/target-dir --strip-components=1
```

**Step 5 — Fix permissions:**
```bash
docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/themes/new-theme
docker exec wp-demo find /var/www/html/wp-content/themes/new-theme -type f -exec chmod 644 {} \;
docker exec wp-demo find /var/www/html/wp-content/themes/new-theme -type d -exec chmod 755 {} \;
```

**Step 6 — Activate via WP-CLI:**
```bash
docker exec wp-demo wp theme activate new-theme --allow-root
docker exec wp-demo wp plugin activate new-plugin --allow-root
```

### Pitfalls

- **Double nesting in ZIPs.** User ZIPs often have `themes/themes/gblocks/` (two-level nesting). Always run `find /extract/path -type d -maxdepth 3` to find the actual theme root (has `style.css`, `functions.php`).
- **No unzip binary in Hermes container.** Use Python's `zipfile` module for inspection and extraction, then `tar` for transport.
- **`--strip-components=N` varies.** `themes/gblocks/` needs `--strip-components=1`. `webp converter/` needs `--strip-components=1` too but target dir must exist.
- **Old plugin may still be in `wp-content/plugins/`.** `tar xzf` to an existing dir OVERWRITES files but does NOT delete old files. `rm -rf /target-dir` first if a clean slate is needed.

## 📍 URL verification pitfall (check from host, not container)

**Problem:** `curl -sL http://localhost:8095/?p=<ID>` from INSIDE the container returns HTTP 000 (curl exit code 7) even though the page exists and returns HTTP 200 from outside.

**Root cause:** Docker internal routing — curl inside `wp-demo` container may not resolve `localhost` correctly. Also, `?p=<ID>` format may get a 301 redirect that fails inside the container.

**Correct approach — check from SSH host or external:**
```bash
# From SSH host (reliable)
ssh root@91.132.57.16 'curl -sL -w "HTTP: %{http_code}" "http://localhost:8095/page-slug/" -o /dev/null'

# From outside (if port is public)
curl -sL -w "%{http_code}" "http://91.132.57.16:8095/page-slug/" -o /dev/null
```

**Always verify with the proper slug URL, not `?p=ID`,** after a rewrite rules flush: `wp rewrite flush --allow-root`.

## 🧹 Clean WordPress Reinstall (DB Reset + New Site)

When user wants to start fresh — drop all data and redeploy theme/plugins from scratch.

### Step 1 — Drop all tables (no mysql CLI in container)

```bash
# Use PHP with $wpdb (mysql binary not available)
ssh host 'docker exec -i wp-demo php' << 'EOF'
<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;
$wpdb->query('SET FOREIGN_KEY_CHECKS = 0');
$tables = $wpdb->get_col('SHOW TABLES');
foreach ($tables as $t) {
    $wpdb->query("DROP TABLE IF EXISTS `$t`");
    echo "Dropped: $t\n";
}
$wpdb->query('SET FOREIGN_KEY_CHECKS = 1');
echo "Done\n";
EOF
```

### Step 2 — Fresh WordPress install

```bash
ssh host "docker exec wp-demo wp core install \
  --url=http://91.132.57.16:8095 \
  --title=\"Site Title\" \
  --admin_user=admin \
  --admin_password=admin \
  --admin_email=admin@example.com \
  --allow-root"
```

### Step 3 — Remove default content & configure

```bash
ssh host "docker exec wp-demo bash -c '
  wp post delete 1 --force --allow-root
  wp post delete 2 --force --allow-root
  wp rewrite structure \"/%postname%/\" --allow-root
  wp rewrite flush --allow-root
'"
```

### Step 4 — Deploy theme/plugins from user ZIP archives

```bash
# Create tarballs from extracted ZIPs
cd /path/to/extracted && tar czf /tmp/theme.tar.gz theme-dir/
cd /path/to/plugin && tar czf /tmp/plugin.tar.gz plugin-dir/

# Copy to host → docker cp → extract → fix permissions
scp /tmp/theme.tar.gz root@host:/tmp/
ssh root@host "docker cp /tmp/theme.tar.gz wp-demo:/tmp/"
ssh root@host "docker exec wp-demo bash -c '
  rm -rf /var/www/html/wp-content/themes/theme-dir
  tar xzf /tmp/theme.tar.gz -C /var/www/html/wp-content/themes/
  chown -R www-data:www-data /var/www/html/wp-content/themes/theme-dir
  find /var/www/html/wp-content/themes/theme-dir -type f -exec chmod 644 {} \\;
  find /var/www/html/wp-content/themes/theme-dir -type d -exec chmod 755 {} \\;
'"
```

### Step 5 — Activate everything

```bash
ssh host "docker exec wp-demo bash -c '
  wp theme activate theme-name --allow-root
  wp plugin activate plugin1 plugin2 --allow-root
  wp plugin deactivate old-plugin --allow-root 2>/dev/null
'"
```

### Step 6 — Verify

```bash
ssh host "curl -s -o /dev/null -w \"%{http_code}\" http://localhost:8095/"
ssh host "docker exec wp-demo wp theme list --allow-root --status=active"
ssh host "docker exec wp-demo wp plugin list --allow-root --status=active"
```

**Питфолл:** `wp db reset` требует mysql CLI, которого нет в контейнере wordpress. Используй PHP + $wpdb для дропа таблиц.

## 📝 Creating Pages/Posts with Large Content (>100KB)

When WP-CLI shell escaping fails for large content (~170KB pages with embedded Gutenberg HTML, SVG, quotes):

### ❌ Do NOT use shell expansion
```bash
# FAILS: content has quotes, $, special chars — shell breaks
wp post create --post_content="$(cat large.html)" --allow-root
```

### ✅ Use PHP + wp_insert_post via SSH pipe

**Step 1 — Write the PHP script in a file:**
```php
<?php
require_once '/var/www/html/wp-load.php';
$content = file_get_contents('/tmp/large_page_content.html');
$post_id = wp_insert_post(array(
    'post_title'    => 'Page Title',
    'post_content'  => $content,
    'post_status'   => 'publish',
    'post_type'     => 'page',
));
echo "Page created: ID $post_id\n";
```

**Step 2 — Copy content file to container:**
```bash
scp content.html root@host:/tmp/
ssh root@host 'docker cp /tmp/content.html wp-demo:/tmp/'
```

**Step 3 — Pipe PHP script into container:**
```bash
cat create_page.php | ssh root@91.132.57.16 'docker exec -i wp-demo php'
```

**Alternative — PHP heredoc via SSH (for small/medium content):**
```bash
ssh root@91.132.57.16 'docker exec -i wp-demo php' << 'PHPEOF'
<?php
require_once '/var/www/html/wp-load.php';
// ... php code ...
PHPEOF
```

**Питфолл:** `$wpdb` methods are available after `wp-load.php` is required. No need for direct DB connection — use WordPress API functions (`wp_insert_post`, `wp_update_post`, etc.).

## 🖌️ Patching CSS files in container — prefer PHP over sed

Shell `sed` with complex content (multi-line insertions, special chars) is error-prone. **Use PHP `file_get_contents` + `str_replace` / `file_put_contents` for reliable file editing.**

### Write patch script
```php
<?php
$file = '/var/www/html/wp-content/themes/gblocks/css/file.css';
$content = file_get_contents($file);
if (!$content) die("Failed to read\n");

// Find insertion point
$pos = strpos($content, '/* marker text */');
if ($pos === false) die("Marker not found\n");

$new_rule = '.new-selector { property: value; }' . "\n";
$content = substr_replace($content, "\n" . $new_rule, $pos, 0);

file_put_contents($file, $content);
echo "OK\n";
```

### Pipe into container
```bash
cat patch.php | ssh root@91.132.57.16 'docker exec -i wp-demo php'
```

### Cover block width constraint (common fix)
When deployed theme is missing width constraint on inner-container, add:
```css
.wp-block-cover > .wp-block-cover__inner-container {
  width: 100%;
  max-width: var(--site-shell-max);
  margin-left: auto;
  margin-right: auto;
  padding-left: var(--site-shell-pad);
  padding-right: var(--site-shell-pad);
  box-sizing: border-box;
}
```

## ⚙️ Disabling Customizer Sections

To remove sections from the Customizer without deleting code, add `return;` early in the `gblocks_customize_register()` function:

```php
function gblocks_customize_register( $wp_customize ) {
    // ... keep base settings (blogname, selective_refresh) ...

    // INSERT return here — everything below won't register
    return;

    $font_choices_raw = gblocks_get_font_choices();
    // ... all custom sections below ...
```

Pipe a PHP patch script:
```php
<?php
$file = '/var/www/html/wp-content/themes/gblocks/inc/customizer.php';
$content = file_get_contents($file);
$search = '$font_choices_raw = gblocks_get_font_choices();';
$insert = "\t// DISABLED: ... \n\treturn;\n\n\t";
$content = str_replace($search, $insert . $search, $content);
file_put_contents($file, $content);
```

## 📄 Static Front Page Setup

```bash
# Create a "Blog" page for posts listing
wp post create --post_type=page --post_title="Блог" --post_status=publish

# Set static front page
wp option update show_on_front page
wp option update page_on_front <PAGE_ID>
BLOG_ID=$(wp post list --post_type=page --post_title="Блог" --field=ID)
wp option update page_for_posts $BLOG_ID
wp rewrite flush
```

## 📦 Deploying Theme/Plugin from Local Cache to Remote Docker

When the theme/plugin source files are in a local cache directory and need to be deployed to the remote server's Docker container:

### 1. Create ZIP archives (Python, since `zip` may not be installed)

```python
import zipfile, os
with zipfile.ZipFile('/tmp/package.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk('/path/to/source-dir'):
        dirs[:] = [d for d in dirs if d not in ('node_modules', '.git')]
        for f in files:
            filepath = os.path.join(root, f)
            arcname = os.path.relpath(filepath, os.path.dirname(source_parent))
            zf.write(filepath, arcname)
```

### 2. Upload ZIPs to remote host and deploy via docker cp

```bash
export SSH_ASKPASS=/tmp/askpass_forge.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0

# Upload
scp -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -o PreferredAuthentications=password \
  /tmp/package.zip root@91.132.57.16:/tmp/

# Unzip on host (not inside container — unzip may be missing)
ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -o PreferredAuthentications=password \
  root@91.132.57.16 '
    unzip -o /tmp/package.zip -d /tmp/extracted/
    docker cp /tmp/extracted/extracted-dir wp-demo:/var/www/html/wp-content/.../target/
'
```

### 3. Fix permissions and activate

```bash
docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/themes/target-dir/
docker exec wp-demo find /var/www/html/wp-content/themes/target-dir/ -type f -exec chmod 644 {} \;
docker exec wp-demo find /var/www/html/wp-content/themes/target-dir/ -type d -exec chmod 755 {} \;
docker exec wp-demo wp --allow-root theme activate target-dir
docker exec wp-demo wp --allow-root plugin activate target-plugin
```

## 🏷️ Comprehensive Theme Rename (gblocks → gbm-template)

When renaming a WordPress theme (directory, text domain, function prefixes, CSS classes, JS variables):

### Strategy: copy + bulk replace on the copy

```bash
# 1. Copy the entire theme directory
cp -r /path/to/old-theme /path/to/new-theme

# 2. Update style.css header
# Theme Name, Theme URI, Description, Text Domain — patch individually

# 3. Bulk replace text domain in PHP files
find /path/to/new-theme -type f \( -name '*.php' -o -name '*.pot' \) \
  -exec sed -i "s/'old-textdomain'/'new-textdomain'/g" {} \;

# 4. Replace double-quoted text domain
find /path/to/new-theme -type f -name '*.php' \
  -exec sed -i 's/"old-textdomain"/"new-textdomain"/g' {} \;

# 5. Replace function prefix
find /path/to/new-theme -type f -name '*.php' \
  -exec sed -i 's/old_prefix_/new_prefix_/g' {} \;

# 6. Replace CSS class prefixes (dot notation)
find /path/to/new-theme -type f -name '*.css' \
  -exec sed -i 's/\.old-prefix-/\.new-prefix-/g' {} \;

# 7. Replace CSS ID prefixes
find /path/to/new-theme -type f -name '*.css' \
  -exec sed -i 's/#old-prefix-/#new-prefix-/g' {} \;

# 8. Replace JS data attributes and variable names
find /path/to/new-theme -type f -name '*.js' \
  -exec sed -i 's/old_prefix/new_prefix/g' {} \;

# 9. Replace PHP enqueue handles
find /path/to/new-theme -type f -name '*.php' \
  -exec sed -i "s/'old-handle-/'new-handle-/g" {} \;
```

### 📋 Class names in block.json / render.php / JS

These have `-` hyphens not `_` underscores, so they're NOT caught by the function prefix sed:

- `block.json`: `"name": "old/card"` → `"name": "new/card"`
- `style.css` / `editor.css`: `.wp-block-old-card` → `.wp-block-new-card`
- `render.php`: CSS class strings in PHP
- `index.js`: `registerBlockType('old/card', ...)`, class name strings

**Fix:** Update these files individually by rewriting them.

### ⚠️ Pitfalls

- **Function prefix replacement also changes CSS class names that contain the prefix.** Check for `.old_prefix_` class names in CSS that become `.new_prefix_` — usually desirable, but verify.
- **Enqueue handles are global** — if both old and new themes are present, they share the same handle namespace. Since only one theme is active at a time, this isn't a practical issue.
- **Customizer section IDs** are stored in the database. Renaming them in PHP means the old DB values won't match the new IDs. If the theme was already configured, copy old DB values to new setting names.
- **style-rtl.css** header needs separate patching (different line endings or structure from style.css).
- **Block class names in existing page content** (`wp-block-old-card`) must be migrated separately via search-replace.

## 🔄 Block Class Migration (mobile-stack-2 → gbm-grid-2-mob)

When renaming a Gutenberg block mode CSS class across the project:

### 1. Update plugin defaults
```php
// gblocks-block-modes.php
'option_class' => 'gbm-grid-2-mob',  // was 'mobile-stack-2'
```

### 2. Add DB migration function
```php
function gbm_migrate_legacy_mode_names() {
    global $wpdb;
    $wpdb->update(
        $wpdb->prefix . 'gblocks_block_modes',
        array('option_class' => 'gbm-grid-2-mob', 'option_label' => '2 в ряд'),
        array('option_class' => 'mobile-stack-2')
    );
}
```

### 3. Update editor.js legacy maps
```javascript
var legacyModeToClassMap = {
    'stack-2': 'gbm-grid-2-mob',  // was 'mobile-stack-2'
};
var classToLegacyModeMap = {
    'gbm-grid-2-mob': 'stack-2',  // was 'mobile-stack-2'
};
```

### 4. Update theme CSS
Replace `.mobile-stack-2` → `.gbm-grid-2-mob` in all CSS files.

### 5. Migrate existing post content
```bash
docker exec wp-demo wp --allow-root search-replace "mobile-stack-2" "gbm-grid-2-mob" --precise --all-tables
docker exec wp-demo wp --allow-root cache flush
```

## 🧩 Moving a Block from Theme to Plugin

When a custom block should be provided by a plugin instead of the theme:

### 1. Copy block directory into plugin
```bash
docker exec wp-demo cp -r /path/to/theme/blocks/card /path/to/plugin/blocks/card
```

### 2. Remove block from theme
```bash
docker exec wp-demo rm -rf /path/to/theme/blocks/card
```

### 3. Register block via plugin with explicit `editor_script`

**✅ RECOMMENDED** — pass `editor_script` as a second parameter to `register_block_type()`:

```php
<?php
function my_plugin_register_blocks() {
    // Register the editor script first
    wp_register_script(
        'my-card-editor',
        plugins_url('blocks/card/index.js', __FILE__),
        ['wp-blocks', 'wp-element', 'wp-block-editor', 'wp-components', 'wp-i18n', 'wp-data'],
        filemtime(__DIR__ . '/blocks/card/index.js'),
        true
    );

    // Pass editor_script in the second arg — this is the reliable way
    register_block_type(__DIR__ . '/blocks/card', array(
        'editor_script' => 'my-card-editor',
    ));
}
add_action('init', 'my_plugin_register_blocks');
```

**❌ AVOID** — setting `$block->editor_script` in `enqueue_block_editor_assets` runs too late; WordPress may have already processed the block's script list.

**❌ AVOID** — `"editorScript": "file:./index.js"` in block.json with complex namespace names (e.g. `gbm-template/card`); WordPress may generate incorrect handles.

### 4. Clean up theme's register-blocks.php
Remove any references to the moved block (auto-discovery loops, editor script registrations, manual handle overrides).

### 5. Verify frontend rendering
```bash
docker exec wp-demo wp --allow-root eval "
    echo do_blocks('<!-- wp:namespace/block-name --><p>Test</p><!-- /wp:namespace/block-name -->');
"
```

## 🔐 SSH Access

The primary SSH method is **key-based** (works reliably):

```bash
ssh -o StrictHostKeyChecking=accept-new -i ~/.ssh/id_ed25519 root@91.132.57.16 '<command>'
```

Or with SCP:
```bash
scp -o StrictHostKeyChecking=accept-new -i ~/.ssh/id_ed25519 /local/file root@91.132.57.16:/tmp/
```

### Fallback: Password-based (SSH_ASKPASS)

If key auth fails, use password-based:

```bash
export SSH_ASKPASS=/tmp/askpass_forge.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0

ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -o PreferredAuthentications=password \
  root@91.132.57.16 '<command>'
```

The askpass script (`/tmp/askpass_forge.sh`) contains:
```bash
#!/bin/sh
echo "@ceTenn1s"
```

## References

- `references/splide-bm-blocks.md` — detailed Splide integration notes for BM Blocks plugin
- `references/theme-rename-patterns.md` — detailed before/after for gblocks → gbm-template rename
