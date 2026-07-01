# Docker Deployment Patterns for WordPress Plugin Dev

## File push to Docker container via SSH

When working with WordPress in Docker containers on a remote host (no volume mounts):

```bash
# Push a local file INTO a Docker container via SSH
cat /tmp/myfile.css | ssh user@host "docker exec -i container-name sh -c 'cat > /path/in/container/file.css && chown www-data:www-data /path/in/container/file.css'"

# Multi-file example
cat /tmp/frontend.css | ssh root@host "docker exec -i wp-demo sh -c 'cat > /var/www/html/wp-content/plugins/my-plugin/assets/frontend.css && chown www-data:www-data /var/www/html/wp-content/plugins/my-plugin/assets/frontend.css'"
```

**Why not `docker cp` via SSH pipe?** `docker cp` requires a real file path, not stdin. Piping to `docker exec -i sh -c 'cat > path'` is more reliable.

## 🚨 Complex content: use base64 to avoid shell mangling

When the file content contains quotes, dollar signs, backticks, or PHP variables, the `cat | ssh` pattern corrupts the file because the shell interprets special characters. **Use base64 encoding instead:**

```bash
# 1. Encode the content as base64
echo 'BASE64_ENCODED_STRING' | base64 -d > /tmp/output-file.php

# 2. Copy into Docker container
docker cp /tmp/output-file.php wp-demo:/var/www/html/wp-content/plugins/plugin/file.php

# 3. Fix permissions
docker exec wp-demo chown www-data:www-data /var/www/html/wp-content/plugins/plugin/file.php
docker exec wp-demo chmod 644 /var/www/html/wp-content/plugins/plugin/file.php
```

**Python pattern for encoding:**
```python
import base64
content = """<?php
function my_func() {
    $var = "contains quotes and $signs";
    echo $var;
}
"""
encoded = base64.b64encode(content.encode()).decode()
print(encoded)
```

**Full SSH pipeline:**
```bash
export SSH_ASKPASS=/tmp/askpass_forge.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0

echo "BASE64_ENCODED_CONTENT" | \
  ssh -o PreferredAuthentications=password \
    root@91.132.57.16 '
      base64 -d > /tmp/myfile.php
      docker cp /tmp/myfile.php wp-demo:/var/www/html/wp-content/plugins/plugin/file.php
      docker exec wp-demo chown www-data:www-data /var/www/html/wp-content/plugins/plugin/file.php
      docker exec wp-demo chmod 644 /var/www/html/wp-content/plugins/plugin/file.php
    '
```

**When to use base64:**
- Content has single or double quotes
- Content has `$` PHP variables
- Content has backticks or other shell special chars
- Content is a PHP/JS file with string literals
- Any time the `cat | ssh` approach produced corrupted output

## WP-CLI in Docker

```bash
# Create page with content from file
CONTENT=$(cat /tmp/page.html)
ssh host "docker exec container wp --allow-root post create --post_type=page --post_title='Title' --post_status=publish --post_content=\"$CONTENT\""

# DB queries when mysql CLI is missing
ssh host 'docker exec container php -r '\''
global $wpdb;
require_once "/var/www/html/wp-load.php";
$table = $wpdb->prefix . "my_table";
$wpdb->update($table, ["column" => "new_value"], ["column" => "old_value"]);
foreach ($wpdb->get_results("SELECT * FROM $table") as $r) echo "$r->id: $r->column\n";
'\'''

# List active plugins
ssh host 'docker exec container wp --allow-root plugin list --status=active --field=name'
```

## 📦 ZIP deploy via host extraction

When `docker exec unzip` is not available in the container:

```bash
# 1. Copy ZIP to host
scp /tmp/package.zip root@host:/tmp/

# 2. Extract on host (not in container)
ssh root@host 'unzip -o /tmp/package.zip -d /tmp/extracted/'

# 3. Copy extracted directory into container
ssh root@host 'docker cp /tmp/extracted/gbm-template wp-demo:/var/www/html/wp-content/themes/'

# 4. Fix permissions
ssh root@host 'docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/themes/gbm-template/'
```

## Moving a block from theme → plugin

When migrating a custom Gutenberg block from a theme's `/blocks/` directory to a plugin:

1. **Copy the block directory** into the plugin: `blocks/block-name/` → `plugin-dir/blocks/block-name/`
2. **Update block.json** — the `style`, `editorStyle`, and `render` paths are relative to block.json itself (e.g. `"file:./style.css"`), so they usually don't need changing
3. **Add `editorScript: "file:./index.js"`** to block.json (WP ≥ 6.5) — WordPress auto-resolves the path and enqueues with correct deps. Remove old manual `wp_enqueue_script()` from the theme
4. **Remove block directory** from the theme
5. **Deactivate/reactivate** the plugin to pick up the block
6. **Verify** via `wp eval "WP_Block_Type_Registry::get_instance()->get_all_registered();"` that the block is registered

### Pitfalls

- `--post_content-file` in WP-CLI may silently produce empty content — always use `$CONTENT` variable approach
- `wp --allow-root` is needed when running as root in container
- File ownership must be `www-data:www-data` or nginx returns 500/403
- Newline escaping in SSH commands: use single quotes for outer shell, double quotes for inner PHP/SQL
- When moving a block from theme to plugin, existing pages using that block keep working IF the block name stays the same (e.g. `gbm-template/card`). Changing the block name breaks existing content
