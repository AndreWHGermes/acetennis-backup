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

## Pitfalls

- `--post_content-file` in WP-CLI may silently produce empty content — always use `$CONTENT` variable approach
- `wp --allow-root` is needed when running as root in container
- File ownership must be `www-data:www-data` or nginx returns 500/403
- Newline escaping in SSH commands: use single quotes for outer shell, double quotes for inner PHP/SQL
