# Gutenberg Rename Plugin — Image Rename by Headings

## Overview

A WordPress plugin that adds two rename capabilities to Gutenberg:

1. **Inline rename** — click any Image/Cover block → Inspector panel "Image Rename" → rename file, title, alt
2. **Mass rename by headings** — sidebar panel "Rename Images" → scans all images on the page, renames each by the nearest H1-H4 heading above it

## PHP Backend

### Constructor hooks (inside `if (is_admin())`)

```php
add_action('wp_ajax_wuc_rename_attachment', array($this, 'ajax_rename_attachment'));
add_action('wp_ajax_wuc_rename_by_headings', array($this, 'ajax_rename_by_headings'));
add_action('enqueue_block_editor_assets', array($this, 'enqueue_gutenberg_rename_js'));
```

### Card block URL updater (prevents broken images after rename)

Custom blocks like `bm/card` store `imageUrl` as a hardcoded attribute — it does NOT auto-update when the file is renamed. This method scans serialized blocks and replaces old URLs:

```php
public function update_card_block_urls($post_id, $url_map) {
    if (empty($url_map)) return 0;
    $post = get_post($post_id);
    if (!$post || empty($post->post_content)) return 0;
    $blocks = parse_blocks($post->post_content);
    $updated = $this->_walk_card_blocks($blocks, $url_map);
    if ($updated > 0) {
        wp_update_post(array(
            "ID" => $post_id,
            "post_content" => wp_slash(serialize_blocks($blocks)),
        ));
    }
    return $updated;
}

private function _walk_card_blocks(&$blocks, $url_map) {
    $count = 0;
    foreach ($blocks as &$block) {
        $name = $block["blockName"] ?? "";
        if ($name === "bm/card" && !empty($block["attrs"]["imageUrl"])) {
            $old = $block["attrs"]["imageUrl"];
            if (isset($url_map[$old])) {
                $block["attrs"]["imageUrl"] = $url_map[$old];
                $count++;
            }
        }
        if (!empty($block["innerBlocks"])) {
            $count += $this->_walk_card_blocks($block["innerBlocks"], $url_map);
        }
    }
    unset($block);
    return $count;
}
```

### Single rename AJAX

```php
public function ajax_rename_attachment() {
    check_ajax_referer('wuc_rename_nonce', 'nonce');
    if (!current_user_can('upload_files')) {
        wp_send_json_error(array('message' => 'No permission'));
    }
    $attachment_id = (int) ($_POST['attachment_id'] ?? 0);
    $new_title = sanitize_text_field(wp_unslash($_POST['new_title'] ?? ''));
    $post_id = (int) ($_POST['post_id'] ?? 0);  // needed for card block URL update
    if (!$attachment_id || !$new_title) {
        wp_send_json_error(array('message' => 'Missing params'));
    }
    $old_url = wp_get_attachment_url($attachment_id);
    $this->rename_attachment_to_title($attachment_id, $new_title, false);
    $title = trim(wp_strip_all_tags($new_title));
    wp_update_post(array('ID' => $attachment_id, 'post_title' => $title));
    update_post_meta($attachment_id, '_wp_attachment_image_alt', $title);
    $new_url = wp_get_attachment_url($attachment_id);
    // Update card block URLs to prevent broken images
    if ($post_id > 0 && $old_url !== $new_url) {
        $this->update_card_block_urls($post_id, array($old_url => $new_url));
    }
    wp_send_json_success(array(
        'message' => 'OK',
        'title'   => $title,
        'file'    => basename(get_attached_file($attachment_id)),
        'url'     => $new_url,
    ));
}
```

### Block content parser — find images by heading

**⚠️ TWO approaches — HTML parser preferred over block parser.**

The block-type-specific parser (`parse_blocks()`) only finds images in `core/image`, `core/gallery`, `core/cover` blocks. Images rendered by custom blocks (bm/card, custom sliders, etc.) are invisible to it.

Use the HTML/DOMDocument approach instead — it renders ALL images regardless of block type and is strictly more robust.

#### ✅ Preferred: HTML DOMDocument parser (catches ALL images)

```php
public function find_images_with_headings($post_id) {
    $post = get_post($post_id);
    if (!$post || empty($post->post_content)) return array();

    // Render blocks to final HTML
    $html = apply_filters('the_content', $post->post_content);
    if (empty($html)) return array();

    $dom = new DOMDocument();
    $libxml_errors = libxml_use_internal_errors(true);
    $dom->loadHTML('<?xml encoding="UTF-8">' . $html);
    libxml_use_internal_errors($libxml_errors);

    $xpath = new DOMXPath($dom);
    // Get all headings and images IN DOCUMENT ORDER
    $nodes = $xpath->query('//*[self::h1 or self::h2 or self::h3 or self::h4 or self::img]');

    $result = array();
    $current_heading = '';
    $post_title = trim($post->post_title);
    if (!empty($post_title)) $current_heading = $post_title; // fallback

    foreach ($nodes as $node) {
        $tag = strtolower($node->tagName);
        if (in_array($tag, array('h1', 'h2', 'h3', 'h4'))) {
            $text = trim($node->textContent);
            if (!empty($text)) $current_heading = $text;
        } elseif ($tag === 'img') {
            if (empty($current_heading)) continue;
            // Extract attachment ID from class="wp-image-NNN"
            $class = $node->getAttribute('class');
            $attachment_id = 0;
            if (preg_match('/wp-image-(\d+)/', $class, $m)) {
                $attachment_id = (int) $m[1];
            }
            // Fallback: check parent figure for wp-image-NNN
            if (!$attachment_id) {
                $parent = $node->parentNode;
                if ($parent && $parent instanceof DOMElement) {
                    if (preg_match('/wp-image-(\d+)/', $parent->getAttribute('class'), $m)) {
                        $attachment_id = (int) $m[1];
                    }
                }
            }
            if ($attachment_id) {
                $result[$attachment_id] = $current_heading;
            }
        }
    }
    return $result; // [attachment_id => heading_text]
}
```

**How it works:**
1. Renders all blocks to final HTML via `apply_filters('the_content', ...)`
2. Uses `DOMXPath` to find ALL `H1-H4` and `<img>` elements in document order
3. For each image, tracks the nearest heading ABOVE it (in DOM order)
4. Extracts `wp-image-NNN` from the `class` attribute
5. Falls back to post title if no headings exist on the page

**Pitfalls with HTML parser:**
- `DOMDocument::loadHTML()` needs `<?xml encoding="UTF-8">` prefix for UTF-8 support
- Suppress libxml errors with `libxml_use_internal_errors()` during parse
- `$node->parentNode` may not be a `DOMElement` — always check `instanceof`
- Only catches images with `wp-image-NNN` class (WordPress-standard) — custom blocks won't have this!

#### Multi-layer attachment ID extraction (for custom blocks)

Custom blocks (like `bm/card`) render images without `wp-image-NNN` class. Use this **three-layer fallback** in the HTML parser:

```php
// After the wp-image-NNN parent figure check...
if (!$attachment_id) {
    // Layer 2: data-image-id attribute (custom blocks like bm/card)
    $data_img_id = $node->getAttribute('data-image-id');
    if ($data_img_id) {
        $attachment_id = (int) $data_img_id;
    }
}
if (!$attachment_id) {
    // Layer 2b: parent's data-image-id (bg-image mode)
    $parent = $node->parentNode;
    if ($parent && $parent instanceof DOMElement) {
        $parent_data = $parent->getAttribute('data-image-id');
        if ($parent_data) $attachment_id = (int) $parent_data;
    }
}
// Layer 3: URL to attachment ID lookup (last resort)
if (!$attachment_id) {
    $src = $node->getAttribute('src');
    if ($src) {
        $url_id = attachment_url_to_postid($src);
        if ($url_id) {
            $attachment_id = $url_id;
        } else {
            $filename = basename(parse_url($src, PHP_URL_PATH));
            if ($filename) {
                global $wpdb;
                $attachment_id = (int) $wpdb->get_var(
                    $wpdb->prepare(
                        "SELECT ID FROM $wpdb->posts WHERE post_type = 'attachment' AND guid LIKE %s LIMIT 1",
                        '%' . $wpdb->esc_like($filename)
                    )
                );
            }
        }
    }
}
```

**To make custom blocks discoverable**, add `data-image-id` and `wp-image-NNN` to rendered HTML:

```php
// In render.php:
$image_id = (int)($attributes['imageId'] ?? 0);

// For <img> tag (top mode):
echo '<img class="wp-image-' . $image_id . '" data-image-id="' . $image_id . '" ... />';

// For wrapper div (bg-image mode - no <img> tag):
echo '<div data-image-id="' . $image_id . '" ...>';
```

Also add `imageId` to `block.json` if not present:
```json
"imageId": { "type": "number", "default": 0 }
```

This ensures future uploads to custom blocks are immediately discoverable. For existing images already in custom blocks, the URL->ID fallback (Layer 3) handles them.

#### ❌ Legacy: Block parser (ONLY finds core/image/gallery/cover)

```php
public function find_images_with_headings($post_id) {
    $post = get_post($post_id);
    if (!$post || empty($post->post_content)) return array();
    $blocks = parse_blocks($post->post_content);
    $result = array();
    $this->walk_blocks_for_images($blocks, '', $result);
    return $result;
}

private function walk_blocks_for_images($blocks, $current_heading, &$result) {
    foreach ($blocks as $block) {
        $block_name = $block['blockName'] ?? '';
        if ($block_name && preg_match('/^core\\/heading$/', $block_name)) {
            $level = $block['attrs']['level'] ?? 2;
            if ($level <= 4 && !empty($block['innerHTML'])) {
                $text = trim(wp_strip_all_tags($block['innerHTML']));
                if ($text) { $current_heading = $text; }
            }
        }
        if ($block_name === 'core/image') {
            $id = (int) ($block['attrs']['id'] ?? 0);
            if ($id && $current_heading) { $result[$id] = $current_heading; }
        }
        if ($block_name === 'core/gallery') {
            foreach ($block['innerBlocks'] as $img_block) {
                if (($img_block['blockName'] ?? '') === 'core/image') {
                    $id = (int) ($img_block['attrs']['id'] ?? 0);
                    if ($id && $current_heading) { $result[$id] = $current_heading; }
                }
            }
        }
        if ($block_name === 'core/cover') {
            $id = (int) ($block['attrs']['id'] ?? 0);
            if ($id && $current_heading) { $result[$id] = $current_heading; }
            if (!empty($block['innerBlocks'])) {
                $this->walk_blocks_for_images($block['innerBlocks'], $current_heading, $result);
            }
        }
        if (!empty($block['innerBlocks'])) {
            $this->walk_blocks_for_images($block['innerBlocks'], $current_heading, $result);
        }
    }
}
```

**Known failure modes (use HTML parser instead):**
- Custom blocks that render images (`bm/card`, custom sliders, etc.) — no `id` attribute in block attrs
- Images nested inside columns/groups/cover as rendered HTML, not serialized blocks
- Freeform HTML containing `<img>` tags not wrapped in a registered block

### Mass rename AJAX

```php
public function ajax_rename_by_headings() {
    check_ajax_referer('wuc_rename_nonce', 'nonce');
    if (!current_user_can('edit_posts')) {
        wp_send_json_error(array('message' => 'No permission'));
    }
    $post_id = (int) ($_POST['post_id'] ?? 0);
    if (!$post_id) {
        wp_send_json_error(array('message' => 'Missing post_id'));
    }
    $map = $this->find_images_with_headings($post_id);
    if (empty($map)) {
        wp_send_json_success(array('renamed' => 0, 'items' => array()));
    }
    $renamed = array();
    $url_map = array();  // collect old→new URL pairs for card block updates
    foreach ($map as $attachment_id => $heading) {
        $old_url = wp_get_attachment_url($attachment_id);
        $this->rename_attachment_to_title($attachment_id, $heading, false);
        $title = trim(wp_strip_all_tags($heading));
        wp_update_post(array('ID' => $attachment_id, 'post_title' => $title));
        update_post_meta($attachment_id, '_wp_attachment_image_alt', $title);
        $new_url = wp_get_attachment_url($attachment_id);
        if ($old_url !== $new_url) {
            $url_map[$old_url] = $new_url;
        }
        $renamed[] = array(
            'id'    => $attachment_id,
            'title' => $title,
            'file'  => basename(get_attached_file($attachment_id)),
            'url'   => $new_url,
        );
    }
    // CRITICAL: update card block imageUrl attrs or they show broken images
    if (!empty($url_map)) {
        $this->update_card_block_urls($post_id, $url_map);
    }
    wp_send_json_success(array('renamed' => count($renamed), 'items' => $renamed));
}
```

### Enqueue Gutenberg JS

```php
public function enqueue_gutenberg_rename_js() {
    $js_path = plugin_dir_path(__FILE__) . 'wuc-gutenberg-rename.js';
    if (!file_exists($js_path)) return;

    wp_enqueue_script(
        'wuc-gutenberg-rename',
        plugins_url('wuc-gutenberg-rename.js', __FILE__),
        array('wp-plugins', 'wp-edit-post', 'wp-element', 'wp-components',
              'wp-data', 'wp-api-fetch', 'wp-i18n', 'wp-block-editor', 'wp-hooks'),
        filemtime($js_path),
        true
    );
    wp_localize_script('wuc-gutenberg-rename', 'wucRename', array(
        'nonce'   => wp_create_nonce('wuc_rename_nonce'),
        'ajaxUrl' => admin_url('admin-ajax.php'),
    ));
}
```

## Gutenberg JS Plugin

### Full `wuc-gutenberg-rename.js`

```js
(function (wp) {
  var el = wp.element.createElement;
  var PanelBody = wp.components.PanelBody;
  var TextControl = wp.components.TextControl;
  var Button = wp.components.Button;
  var Spinner = wp.components.Spinner;
  var Notice = wp.components.Notice;
  var addFilter = wp.hooks.addFilter;
  var registerPlugin = wp.plugins.registerPlugin;
  var PluginSidebarMoreMenuItem = wp.editPost.PluginSidebarMoreMenuItem;
  var PluginSidebar = wp.editPost.PluginSidebar;
  var select = wp.data.select;
  var InspectorControls = wp.blockEditor.InspectorControls;
  var apiFetch = wp.apiFetch;

  var ajaxUrl = window.wucRename ? window.wucRename.ajaxUrl : ajaxurl;
  var nonce = window.wucRename ? window.wucRename.nonce : '';

  // ===== 1. INSPECTOR CONTROL — RENAME SINGLE IMAGE =====

  function imageRenameControl(BlockEdit) {
    return function (props) {
      var blockName = props.name;
      var imageId = blockName === 'core/image' ? (props.attributes.id || 0)
                  : blockName === 'core/cover' ? (props.attributes.id || 0) : 0;

      if (!imageId) return el(BlockEdit, props);

      return el(
        wp.element.Fragment, null,
        el(BlockEdit, props),
        el(InspectorControls, null, el(RenamePanel, {
          attachmentId: imageId,
          setAttributes: props.setAttributes,
        }))
      );
    };
  }

  function RenamePanel(props) {
    var attachmentId = props.attachmentId;
    var setAttributes = props.setAttributes;
    var nameField = wp.element.useState('');
    var name = nameField[0], setName = nameField[1];
    var status = wp.element.useState('idle');
    var statusState = status[0], setStatus = status[1];
    var message = wp.element.useState('');
    var msgText = message[0], setMsgText = message[1];

    function doRename() {
      if (!name.trim()) return;
      setStatus('loading');
      setMsgText('');
      var fd = new window.FormData();
      fd.append('action', 'wuc_rename_attachment');
      fd.append('attachment_id', attachmentId);
      fd.append('new_title', name.trim());
      fd.append('nonce', nonce);

      apiFetch({ url: ajaxUrl, method: 'POST', body: fd })
        .then(function (r) {
          if (r.success) {
            setStatus('success');
            setMsgText('Renamed to: ' + r.data.title);
            setName('');
            if (setAttributes) setAttributes({ alt: r.data.title });
          } else {
            setStatus('error');
            setMsgText(r.data ? (r.data.message || 'Error') : 'Error');
          }
        }).catch(function () {
          setStatus('error');
          setMsgText('Request failed');
        });
    }

    var statusEl = null;
    if (statusState === 'loading') statusEl = el(Spinner);
    else if (statusState === 'success')
      statusEl = el(Notice, { status: 'success', isDismissible: false }, msgText);
    else if (statusState === 'error')
      statusEl = el(Notice, { status: 'error', isDismissible: false }, msgText);

    return el(PanelBody, { title: 'Image Rename', initialOpen: false, icon: 'edit' },
      el('p', { style: { fontSize: '12px', color: '#757575' } }, 'ID: ' + attachmentId),
      el(TextControl, {
        label: 'New name', value: name,
        placeholder: 'Enter new name...',
        onChange: function (v) { setName(v); setMsgText(''); setStatus('idle'); },
      }),
      el(Button, { isPrimary: true, disabled: statusState === 'loading' || !name.trim(),
                    onClick: doRename, style: { marginTop: '4px' } },
        statusState === 'loading' ? 'Renaming...' : 'Rename'),
      statusEl
    );
  }

  addFilter('editor.BlockEdit', 'wuc/gutenberg-rename', imageRenameControl);

  // ===== 2. SIDEBAR — MASS RENAME BY HEADINGS =====

  function MassRenameSidebar() {
    var renameStatus = wp.element.useState('idle');
    var state = renameStatus[0], setState = renameStatus[1];
    var renameResult = wp.element.useState(null);
    var data = renameResult[0], setData = renameResult[1];

    function doMassRename() {
      setState('loading');
      setData(null);
      var fd = new window.FormData();
      fd.append('action', 'wuc_rename_by_headings');
      fd.append('post_id', select('core/editor').getCurrentPostId());
      fd.append('nonce', nonce);

      apiFetch({ url: ajaxUrl, method: 'POST', body: fd })
        .then(function (r) {
          if (r.success) { setState('done'); setData(r.data); }
          else { setState('error'); setData({ message: 'Error' }); }
        }).catch(function () { setState('error'); setData({ message: 'Request failed' }); });
    }

    var resultEl = null;
    if (state === 'loading') {
      resultEl = el('div', { style: { padding: '12px' } }, el(Spinner), ' Scanning...');
    } else if (state === 'done' && data && data.renamed > 0) {
      var items = (data.items || []).map(function (item) {
        return el('li', { key: item.id, style: { fontSize: '12px' } },
          item.title + ' → ' + item.file);
      });
      resultEl = el('div', { style: { padding: '0 12px' } },
        el(Notice, { status: 'success', isDismissible: false },
          'Renamed ' + data.renamed + ' images'),
        el('ul', { style: { margin: '8px 0', listStyle: 'none', padding: 0 } }, ...items)
      );
    } else if (state === 'done') {
      resultEl = el('div', { style: { padding: '0 12px' } },
        el(Notice, { status: 'info', isDismissible: false },
          data.renamed === 0 ? 'No images found with headings' : 'Done'));
    } else if (state === 'error') {
      resultEl = el('div', { style: { padding: '0 12px' } },
        el(Notice, { status: 'error', isDismissible: false }, data ? data.message : 'Error'));
    }

    return el(wp.element.Fragment, null,
      el(PluginSidebarMoreMenuItem, { target: 'wuc-mass-rename', icon: 'images-alt2' },
        'Rename Images'),
      el(PluginSidebar, { name: 'wuc-mass-rename', title: 'Rename Images by Headings',
                           icon: 'images-alt2' },
        el('div', { style: { padding: '12px' } },
          el('p', { style: { fontSize: '13px', margin: '0 0 12px' } },
            'Find all images on this page and rename them by the nearest heading (H1-H4) above each.'),
          el(Button, { isPrimary: true, disabled: state === 'loading', onClick: doMassRename },
            state === 'loading' ? 'Scanning...' : 'Rename All by Headings'),
          resultEl
        )
      )
    );
  }

  registerPlugin('wuc-mass-rename', { icon: 'images-alt2', render: MassRenameSidebar });
})(window.wp);
```

## 🏷️ Unique filename hash

When renaming via `rename_attachment_to_title()`, a **unique hash token** is now appended to prevent filename collisions between different uploads with the same title:

```
staircase-a1b2c3d4.jpg         # slug + first 8 chars of MD5 of file content
staircase-b7c8d9e0.jpg         # same slug, different file → different hash
```

This matches `rename_uploaded_file()`'s upload-time behavior:

```php
$hash = '';
if ($file && file_exists($file)) {
    $hash = @md5_file($file);
}
$token = $this->build_unique_name_token($hash);  // first 8 hex chars
$target_basename = wp_unique_filename($directory, $slug . '-' . $token . '.' . $extension);
```

## Architecture Flow

### Single rename:
User clicks image → Inspector panel opens → types name → clicks Rename
→ AJAX POST to `admin-ajax.php?action=wuc_rename_attachment`
→ PHP renames file on disk, updates post_title, alt
→ JS updates block alt attribute

### Mass rename:
User opens sidebar → clicks "Rename All by Headings"
→ AJAX POST to `admin-ajax.php?action=wuc_rename_by_headings`
→ PHP: `parse_blocks()` → recursive walk → map images to nearest heading
→ rename each attachment → return results list

## 🏷️ Unique filename hash

When renaming via `rename_attachment_to_title()`, a **unique hash token** is appended to prevent filename collisions:

```
staircase-a1b2c3d4.jpg         # slug + first 8 chars of MD5 of file content
```

Implementation (inside `rename_attachment_to_title()`):

```php
$hash = '';
if ($file && file_exists($file)) {
    $hash = @md5_file($file);
}
$token = $this->build_unique_name_token($hash);  // substr($hash, 0, 8)
$target_basename = wp_unique_filename($directory, $slug . '-' . $token . '.' . $extension);
```

Also checks if already named with this slug+token to avoid redundant renames:

```php
if (preg_match('/^' . preg_quote($slug, '/') . '-' . preg_quote($token, '/') . '(?:-\d+)?$/', $current_basename)) {
    // already named correctly — skip
}
```

## 🧩 Gutenberg JS post_id for single rename

When renaming from the Inspector panel, pass the current post ID so the PHP can update card block URLs:

```diff
 var formData = new window.FormData();
 formData.append('action', 'wuc_rename_attachment');
+var currentPostId = wp.data.select('core/editor').getCurrentPostId();
 formData.append('attachment_id', attachmentId);
 formData.append('new_title', nameField.trim());
+formData.append('post_id', currentPostId);
 formData.append('nonce', nonce);
```

## 📦 Media field JS — nonce sharing

Both `wuc-media-field.js` (upload prompt) and `wuc-gutenberg-rename.js` (rename panel) need the AJAX nonce. The nonce and `ajaxUrl` are localized into BOTH scripts:

```php
// In wuc-media-field.js enqueue:
wp_localize_script('wuc-media-field', 'wucL10n', array(
    'ajaxUrl' => admin_url('admin-ajax.php'),
    'nonce'   => wp_create_nonce('wuc_rename_nonce'),
    // ... labels ...
));

// In wuc-gutenberg-rename.js enqueue:
wp_localize_script('wuc-gutenberg-rename', 'wucRename', array(
    'ajaxUrl' => admin_url('admin-ajax.php'),
    'nonce'   => wp_create_nonce('wuc_rename_nonce'),
));
```

In JS, prefer `wucL10n` first (always loaded), fallback to `wucRename`:

```js
var ajaxUrl = (window.wucL10n && window.wucL10n.ajaxUrl) || (window.wucRename && window.wucRename.ajaxUrl) || '';
var nonceVal = (window.wucL10n && window.wucL10n.nonce) || (window.wucRename && window.wucRename.nonce) || '';
```

The nonce action `wuc_rename_nonce` covers both single rename and mass rename AJAX handlers in PHP.

## 🧩 Gutenberg JS post_id for single rename

When renaming from the Inspector panel, pass the current post ID so the PHP can update card block URLs:

```diff
 var formData = new window.FormData();
 formData.append('action', 'wuc_rename_attachment');
+var currentPostId = wp.data.select('core/editor').getCurrentPostId();
 formData.append('attachment_id', attachmentId);
 formData.append('new_title', nameField.trim());
+formData.append('post_id', currentPostId);
 formData.append('nonce', nonce);
```
