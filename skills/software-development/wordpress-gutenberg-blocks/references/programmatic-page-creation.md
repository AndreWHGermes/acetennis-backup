# Programmatic Gutenberg Page Creation — Full Rework (2026-07-10)

## Context
Created a long-form content page for детский теннис (children's tennis) on a WP 7.0.1 site running the `gbm-template` theme with `gblocks-block-modes` plugin. Initial version had ~50% invalid blocks in Gutenberg editor. Debugged and fixed across 3 iterations.

## Root Cause
The saved HTML in `post_content` must EXACTLY match what each block's `save()` JavaScript function outputs. Even minor differences cause "This block contains unexpected or invalid content" in the editor.

## Debugging Process

### Step 1: Verify parse_blocks() output
```bash
ssh -i ~/.ssh/id_ed25519 root@HOST \
  "docker exec wp-demo php -r '
    require \"/var/www/html/wp-load.php\";
    \$p = get_post(POST_ID);
    \$blocks = parse_blocks(\$p->post_content);
    foreach (\$blocks as \$b) {
        echo (\$b[\"blockName\"] ?? \"freeform\") . \"\\n\";
    }
  '"
```

Freeform blocks with contentLen=0 are normal whitespace. Named blocks should be the actual content sections.

### Step 2: Key discoveries

| Issue | Symptom | Fix |
|-------|---------|-----|
| `-->` vs ` -->` | All blocks parsed as freeform | Must have space before `-->` in block comments |
| Missing `wp-block-heading` | Heading blocks invalid in editor | Always add `class="wp-block-heading"` to `<hN>` tags |
| Missing `wp-block-list` | List blocks invalid in editor | Always add `class="wp-block-list"` to `<ul>` tags |
| `wp-block-group__inner-container` | Group blocks invalid (WP 6.3+) | Remove inner-container div — WP 7.0.1 doesn't use it |
| Function name `_e()` | PHP fatal: redeclared | Conflict with WP translation function. Use `_esc()` instead |
| Function name `esc_html()` | PHP fatal: redeclared | Conflict with WP formatting function. Use `_esc()` or `esc_attr()` |
| `wp_slash()` on post_content | Double-escaped quotes break block parsing | wp_insert_post handles slashing. Do NOT add wp_slash() |

### Step 3: Verify block structure

Use the template at `templates/create-page.php` as starting point. The `g()` function pattern:
```php
function g($attrs, $inner) {
    $classes = 'wp-block-group';
    if (!empty($attrs['className'])) $classes .= ' ' . $attrs['className'];
    $json = json_encode($attrs, JSON_UNESCAPED_UNICODE);
    return "<!-- wp:group {$json} -->\n<div class=\"{$classes}\">{$inner}</div>\n<!-- /wp:group -->\n";
}
```

Note: no `is-layout-grid` class in the wrapper. That class is added dynamically by WordPress during render_block(). Including it in saved HTML would cause a mismatch with the block's save() output.

### Step 4: Test before trusting

Run a minimal test before generating the full page:
```bash
# 1. Write a minimal test to a temp file
cat > /tmp/gutenberg-test.php << 'EOF'
<?php
require '/var/www/html/wp-load.php';
$content = '<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group"><!-- wp:group {"className":"card"} -->
<div class="wp-block-group card"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Test</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Content</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group --></div>
<!-- /wp:group -->';
$blocks = parse_blocks($content);
foreach ($blocks as $b) {
    echo ($b['blockName'] ?? 'freeform') . ' innerBlocks=' . count($b['innerBlocks']) . "\n";
}
EOF

# 2. Upload and run
cat /tmp/gutenberg-test.php | ssh HOST "docker exec -i wp-demo sh -c 'cat > /tmp/gutenberg-test.php'"
ssh HOST "docker exec wp-demo php /tmp/gutenberg-test.php 2>/dev/null"
```

Expected output for a valid nested grid:
```
core/group innerBlocks=N
```

If you see `freeform` instead of `core/group`, check the `-->` spacing.

## Setting up environment for page generation

```bash
# Write a PHP script locally
cat > /tmp/create-page.php << 'MYEOF'
<?php
require '/var/www/html/wp-load.php';
// ... your content generation code ...
MYEOF

# Upload to WP container
cat /tmp/create-page.php | ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec -i wp-demo sh -c 'cat > /tmp/create-page.php'"

# Run it
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php /tmp/create-page.php 2>/dev/null"
```

## Key WP version differences (WP 7.0.1)

- `core/group` with layout grid: NO `wp-block-group__inner-container` wrapper (removed in WP 6.3)
- Use `columnCount` instead of `columns` in layout config: `{"type":"grid","columnCount":3}`
- Swiper v11 for sliders (replaced Splide on this project)

## Examining saved content

To debug block parsing issues:
```php
$p = get_post(POST_ID);
echo substr($p->post_content, 0, 1000); // raw HTML comments
$blocks = parse_blocks($p->post_content);
foreach ($blocks as $b) {
    $n = $b['blockName'] ?? 'freeform';
    $ib = count($b['innerBlocks']);
    $cl = strlen(trim($b['innerContent'][0] ?? ''));
    echo "#: {$n} innerBlocks={$ib} contentLen={$cl}\n";
}
```

Frontend rendering test:
```php
$html = apply_filters('the_content', $p->post_content);
echo "Rendered: " . strlen($html) . " chars\n";
echo "Has errors: " . (strpos($html, 'Warning') !== false || strpos($html, 'Error') !== false ? 'YES' : 'no') . "\n";
```

## Output verification checklist

Before telling the user it's done:
- [ ] `curl -sL URL | grep -oP 'class="[^"]*wp-block-group[^"]*"' | head -5` — groups have correct classes
- [ ] `curl -sL URL | grep -oP 'gbm-slider-3|is-layout-grid|gbm-quote-accent'` — gbm classes present
- [ ] `curl -sL URL | grep -c 'wp-block-heading'` — headings have wp-block-heading class
- [ ] `curl -sL URL | grep -c 'wp-block-list'` — lists have wp-block-list class
- [ ] Browser: no JS console errors
- [ ] Browser: page returns 200

## ⚠️ REST API 401 error — wp_insert_post as workaround

**Session discovery (2026-07-10):** Creating pages via WP REST API with Application Passwords returned:

```
ERROR 401: Sorry, you are not allowed to create posts as this user.
```

This happened even though the Application Password was freshly generated and the user was admin. The REST API `wp/v2/pages` endpoint rejects post creation from Application Password auth on this server.

**Working alternative:** Use `wp_insert_post()` inside a PHP script running in the container:

```php
require '/var/www/html/wp-load.php';

// Delete old version if re-creating
$old = get_page_by_path('page-slug', OBJECT, 'page');
if ($old) wp_delete_post($old->ID, true);

$post_id = wp_insert_post([
    'post_title'    => 'Page Title',
    'post_content'  => $content,  // Gutenberg block markup
    'post_status'   => 'publish',
    'post_type'     => 'page',
    'post_author'   => 1,
    'post_name'     => 'page-slug',
]);

if (is_wp_error($post_id)) {
    echo "ERROR: " . $post_id->get_error_message() . "\n";
    exit(1);
}
echo "Page created! ID: {$post_id}\n";
echo "URL: " . get_permalink($post_id) . "\n";
```

**Deploy pattern:**
```bash
cat /tmp/script.php | ssh -i ~/.ssh/id_ed25519 root@HOST \
  "docker exec -i wp-demo sh -c 'cat > /tmp/script.php'"
ssh -i ~/.ssh/id_ed25519 root@HOST \
  "docker exec wp-demo php /tmp/script.php 2>/dev/null"
```

### Post-creation block verification

After `wp_insert_post`, verify blocks parsed correctly:

```php
$saved = get_post($post_id);
$blocks = parse_blocks($saved->post_content);
$named = 0; $free = 0;
foreach ($blocks as $b) {
    if ($b['blockName']) $named++; else $free++;
}
echo "Blocks: {$named} named, {$free} freeform\n";
```

**Expected ratio:** ~50% freeform is normal (whitespace between block comments). The existing front page had 32 freeform out of 65 total. A 12-named / 12-freeform result for a 12-section page is healthy. Freeform with `contentLen=0` is just whitespace and ignored by the editor. If freeform > named, check `-->` spacing (space before `-->` is mandatory).

### Helper patterns from the детский теннис page session

The `sec()` wrapper shortcut proved useful for repetitive section creation:

```php
function sec($inner) {
    return g(['align' => 'wide', 'style' => ['spacing' => ['padding' => ['top' => '40px', 'bottom' => '40px']]]], $inner);
}
```

Combined with `card()`:
```php
function card($inner) {
    return g(['className' => 'card'], $inner);
}
```

**Key insight:** The `-->` spacing fix (`<!-- wp:group {$json} -->` with space before `-->`) was the critical fix that made `parse_blocks()` recognize blocks as named instead of freeform. A test with the `-->` (no space) pattern produced "0 named, 1 freeform" — with the space, it correctly parsed as nested `core/group` with innerBlocks.
