# Media Uploader Custom Field — Image Title

## Goal

Add a text field to the WordPress media uploader (both Media Library page and modal) that lets the user enter a custom name for the image. This name is used for:
- **File name** (transliterated to Latin, sanitized)
- **Attachment title** (post_title)
- **ALT text** (_wp_attachment_image_alt)

If the field is left empty, the original behavior applies (name from post/page title).

## Architecture

Two files needed:

```
your-plugin/
├── your-plugin.php      # PHP: hook into plupload, handle the param
└── wuc-media-field.js   # JS: inject field, pass value, Gutenberg hooks
```

## PHP — Plugin Side

### 1. Add the field to Media Library page (`post-upload-ui`)

```php
if (is_admin()) {
    add_action('post-upload-ui', array($this, 'render_upload_field'));
}

public function render_upload_field() {
    ?>
    <div class="wuc-upload-field" style="background:#f0f6fc;padding:12px 16px;margin:12px 0;border:1px solid #c5d9ed;border-radius:4px;">
        <label for="wuc-custom-title" style="display:block;margin-bottom:4px;font-weight:600;">
            <?php esc_html_e('Image title', 'text-domain'); ?>
        </label>
        <input type="text" id="wuc-custom-title" style="width:100%;padding:8px;border:1px solid #8c8f94;border-radius:4px;"
            placeholder="<?php esc_attr_e('Leave empty — will use post/page title', 'text-domain'); ?>" />
        <p class="description" style="margin:4px 0 0;color:#646970;">
            <?php esc_html_e('Sets the file name, attachment title, and alt text.', 'text-domain'); ?>
        </p>
    </div>
    <?php
}
```

### 2. Enqueue JS on ALL admin pages (no screen filter)

```php
add_action('admin_enqueue_scripts', array($this, 'enqueue_media_js'));

public function enqueue_media_js() {
    if (!is_admin()) {
        return;  // No screen-id filter — load everywhere to catch all upload contexts
    }
    wp_enqueue_script(
        'wuc-media-field',
        plugins_url('wuc-media-field.js', __FILE__),
        array('jquery', 'wp-hooks', 'wp-api-fetch', 'wp-media-utils'),
        //            ^^^^^^^^^^^^  ^^^^^^^^^^^^^^^  ^^^^^^^^^^^^^^^
        // CRITICAL: Gutenberg hooks (wp.hooks, wp.apiFetch, wp.mediaUtils)
        // must be explicit deps. Without them, addFilter('mediaUpload', ...)
        // and apiFetch.use() silently fail because these globals aren't loaded yet.
        filemtime(plugin_dir_path(__FILE__) . 'wuc-media-field.js'),
        true
    );
    wp_localize_script('wuc-media-field', 'wucL10n', array(
        'label'            => __('Image title', 'text-domain'),
        'placeholder'      => __('Leave empty — will use post/page title', 'text-domain'),
        'description'      => __('Sets file name, title, and alt text.', 'text-domain'),
        'gutenbergPrompt'  => __('Enter image title (or leave empty for auto):', 'text-domain'),
    ));
}
```

Do NOT filter by screen ID — some contexts (custom post types, Gutenberg modals) don't match `upload`/`post`/`page`. Load on all admin pages.

### 3. Read custom title from request in pre-upload filter

```php
add_filter('wp_handle_upload_prefilter', array($this, 'rename_uploaded_file'));

public function rename_uploaded_file($file) {
    $custom_title = $this->get_custom_title_from_request();
    if ($custom_title !== '') {
        $base_name = $custom_title;
    } else {
        $base_name = $this->resolve_upload_base_name();
    }
    // ... build slug, append hash token, set $file['name'] ...
}

private function get_custom_title_from_request() {
    if (isset($_REQUEST['wuc_custom_title'])) {
        $title = sanitize_text_field(wp_unslash($_REQUEST['wuc_custom_title']));
        if (is_string($title) && trim($title) !== '') {
            return trim($title);
        }
    }
    return '';
}
```

Do NOT read `php://input` — for multipart uploads (both legacy plupload and REST API), `$_REQUEST` (which includes `$_POST`) already contains form fields from the multipart body. `php://input` is consumed by WordPress before your filter runs and will be empty or corrupt.

### 4. Save and apply after attachment is created

```php
add_action('add_attachment', array($this, 'handle_new_attachment'), 20);

public function handle_new_attachment($attachment_id) {
    $this->remember_custom_title_for_attachment($attachment_id);
    $this->fill_attachment_meta_from_context($attachment_id);
}

private function remember_custom_title_for_attachment($attachment_id) {
    $title = $this->get_custom_title_from_request();
    if ($title !== '') {
        update_post_meta($attachment_id, '_wuc_custom_title', $title);
    }
}

public function fill_attachment_meta_from_context($attachment_id) {
    // Check for custom title meta first
    $custom_title = get_post_meta($attachment_id, '_wuc_custom_title', true);
    if (is_string($custom_title) && trim($custom_title) !== '') {
        $title = trim(wp_strip_all_tags($custom_title));
        if ($title !== '') {
            wp_update_post(array(
                'ID' => $attachment_id,
                'post_title' => $title,
            ));
            update_post_meta($attachment_id, '_wp_attachment_image_alt', $title);
        }
        delete_post_meta($attachment_id, '_wuc_custom_title');  // Clean up
        return;
    }
    // Fallback: parent post title (existing logic)
}
```

## JavaScript — Uploader Field

### 1. Inject field for all upload contexts (plupload)

The `post-upload-ui` action only works on the Media Library page (upload.php). For the media modal (page/post editor), inject via JS:

```javascript
(function ($) {
  'use strict';

  var FIELD_ID = 'wuc-custom-title';

  function fieldHTML() {
    return (
      '<div class="wuc-title-section" style="background:#f0f6fc;padding:10px 12px;margin:0 0 12px;border:1px solid #c5d9ed;border-radius:4px;">' +
        '<label for="' + FIELD_ID + '" style="display:block;margin-bottom:4px;font-weight:600;">' +
          (window.wucL10n ? wucL10n.label : 'Image title') +
        '</label>' +
        '<input type="text" id="' + FIELD_ID + '" style="width:100%;padding:7px 8px;border:1px solid #8c8f94;border-radius:4px;"' +
          ' placeholder="' + (window.wucL10n ? wucL10n.placeholder : 'Leave empty') + '" />' +
        '<p class="description" style="margin:4px 0 0;font-size:12px;color:#646970;">' +
          (window.wucL10n ? wucL10n.description : 'Sets file name, title, and alt') +
        '</p>' +
      '</div>'
    );
  }

  function getVal() {
    // 1. Try DOM field (Media Library / Media Modal)
    var el = document.getElementById(FIELD_ID);
    if (el && el.value.trim()) return el.value.trim();
    // 2. Fallback to globally stored value (Gutenberg prompt)
    if (window.wucLastTitle) return window.wucLastTitle;
    return '';
  }

  function injectField() {
    if (document.getElementById(FIELD_ID)) return;

    // Try various selectors for modal + library page
    var $target;
    if ($('.uploader-inline .media-uploader').length)
      $target = $('.uploader-inline .media-uploader');
    else if ($('.uploader-inline .instructions').length)
      $target = $('.uploader-inline .instructions');
    else if ($('.uploader-inline').length)
      $target = $('.uploader-inline');
    else if ($('#media-upload-form').length)
      $('#media-upload-form').prepend(fieldHTML());

    if ($target && $target.length) $target.before(fieldHTML());
  }

  // Inject on DOM ready + modal open events
  $(injectField);
  $(document).on('click', '.page-title-action, .media-menu-item, .upload-view-toggle', function () {
    setTimeout(injectField, 300);
  });

  // Intercept wp.media.editor.open for programmatic openings
  if (window.wp && wp.media && wp.media.editor) {
    var origOpen = wp.media.editor.open;
    wp.media.editor.open = function (editor) {
      var frame = origOpen.call(this, editor);
      setTimeout(injectField, 300);
      return frame;
    };
  }
```

### 2. Pass value to plupload (legacy uploader)

**CRITICAL:** plupload does NOT use jQuery.ajax — `ajaxSend` will NEVER fire. Three-layer strategy for reliability:

```javascript
  // ===== LAYER 1: setInterval sync — always keeps plupload settings in sync =====
  setInterval(function () {
    if (window.wp && wp.Uploader && wp.Uploader.uploader) {
      var val = getVal();
      if (val) {
        wp.Uploader.uploader.settings.multipart_params.wuc_custom_title = val;
      } else {
        delete wp.Uploader.uploader.settings.multipart_params.wuc_custom_title;
      }
    }
  }, 300);

  // ===== LAYER 2: BeforeUpload event — fires right before HTTP request =====
  function hookPlupload(up) {
    if (!up || typeof up.bind !== 'function') return;
    up.bind('BeforeUpload', function () {
      var val = getVal();
      if (val && up.settings && up.settings.multipart_params) {
        up.settings.multipart_params.wuc_custom_title = val;
      }
    });
  }

  // ===== LAYER 3: Wrap wp.Uploader constructor — hooks EVERY new instance =====
  // The media modal creates its OWN wp.Uploader instance. Without this wrapper,
  // the modal's uploader doesn't get the BeforeUpload hook.
  if (window.wp && wp.Uploader) {
    var origWpUploader = wp.Uploader;
    wp.Uploader = function (opts) {
      var up = new origWpUploader(opts);
      if (up.uploader) hookPlupload(up.uploader);
      return up;
    };
    // Copy static properties to the wrapper
    var keys = Object.keys(origWpUploader);
    for (var k = 0; k < keys.length; k++) {
      wp.Uploader[keys[k]] = origWpUploader[keys[k]];
    }
    wp.Uploader.uploader = origWpUploader.uploader;
  }
```

### 3. Pass value to REST API (Gutenberg) — ⚠️ legacy approach, see §4 for preferred method

Gutenberg uses `wp.apiFetch` for media uploads. Use middleware with FormData.append():

```javascript
  if (window.wp && wp.apiFetch && wp.apiFetch.use) {
    wp.apiFetch.use(function (options, next) {
      if (
        options.path &&
        options.path.indexOf('wp/v2/media') !== -1 &&
        (!options.method || options.method === 'POST')
      ) {
        var val = getVal();
        if (val) {
          options.data = options.data || {};
          if (options.data instanceof FormData) {
            options.data.append('wuc_custom_title', val);
          } else {
            options.data.wuc_custom_title = val;
          }
        }
      }
      return next(options);
    });
  }
```

**IMPORTANT:** For FormData, use `.append()` — direct property assignment does NOT add a field to the multipart body. The key difference: `options.data.wuc_custom_title = val` silently fails for FormData objects.

### 3b. ✅ Preferred Gutenberg approach: post-upload title update

**The `apiFetch.use()` + `fetch` wrapper middleware approach silently fails** in some Gutenberg/WordPress versions — the appended title never reaches the server, and gets overwritten by the post title. The reliable approach: **let the upload complete normally, then update the attachment via a second REST API call + AJAX rename.**

```javascript
  window.wucLastTitle = '';

  if (window.wp && wp.hooks && wp.hooks.addFilter) {
    wp.hooks.addFilter('mediaUpload', 'wuc-media-field', function (upload) {
      return function (payload) {
        if (!window.wucLastTitle) {
          var title = window.prompt(
            window.wucL10n ? wucL10n.gutenbergPrompt : 'Enter image title (or leave empty):',
            ''
          );
          window.wucLastTitle = (title && title.trim()) ? title.trim() : '';
        }

        var origOnFileChange = payload.onFileChange;
        var titleToApply = window.wucLastTitle;

        if (titleToApply && origOnFileChange) {
          payload.onFileChange = function (mediaItems) {
            origOnFileChange(mediaItems);
            if (mediaItems && mediaItems.length) {
              mediaItems.forEach(function (item) {
                if (item && item.id && item.url &&
                    item.url.indexOf('blob:') !== 0 &&
                    window.wucLastTitle) {
                  var title = window.wucLastTitle;
                  window.wucLastTitle = '';

                  // 1. Update title + alt via REST API
                  wp.apiFetch({
                    path: '/wp/v2/media/' + item.id,
                    method: 'POST',
                    data: { title: title, alt_text: title }
                  }).catch(function () {});

                  // 2. Rename file on disk via AJAX
                  var fd = new window.FormData();
                  fd.append('action', 'wuc_rename_attachment');
                  fd.append('attachment_id', item.id);
                  fd.append('new_title', title);
                  if (wp.data && wp.data.select && wp.data.select('core/editor')) {
                    fd.append('post_id', wp.data.select('core/editor').getCurrentPostId() || 0);
                  }
                  var ajaxUrl = (window.wucL10n && window.wucL10n.ajaxUrl) || ajaxurl;
                  var nonceVal = (window.wucL10n && window.wucL10n.nonce) || '';
                  if (ajaxUrl && nonceVal) {
                    fd.append('nonce', nonceVal);
                    window.fetch(ajaxUrl, { method: 'POST', body: fd }).catch(function () {});
                  }
                }
              });
            }
          };
        }
        return upload(payload);
      };
    });
  }
```

Requires `ajaxUrl` and `nonce` in the localized data:
```php
wp_localize_script('wuc-media-field', 'wucL10n', array(
    // ... existing fields ...
    'ajaxUrl' => admin_url('admin-ajax.php'),
    'nonce'   => wp_create_nonce('wuc_rename_nonce'),
));
```

### 4. Gutenberg-specific: Legacy mediaUpload filter (less reliable)

**The problem:** Gutenberg's `MediaUpload` component (used by Image/File/Gallery blocks) does NOT open the standard WordPress media modal. It opens a different upload dialog where the JS-injected DOM field from section 1 never appears. The file starts uploading as soon as the user selects it from the file picker — no opportunity to type a name.

**The solution:** Three-layer defensive strategy:

```javascript
  // Store prompt result globally (bridges the async gap between
  // mediaUpload filter and the actual apiFetch/fetch call)
  window.wucLastTitle = '';

  // Layer 1: Intercept Gutenberg's mediaUpload filter
  // Fires when user selects a file from the picker. We prompt BEFORE
  // the upload proceeds, and also try passing via additionalData.
  if (window.wp && wp.hooks && wp.hooks.addFilter) {
    wp.hooks.addFilter('mediaUpload', 'wuc-media-field', function (upload) {
      return function (payload) {
        if (!window.wucLastTitle) {
          var title = window.prompt(
            window.wucL10n ? wucL10n.gutenbergPrompt : 'Enter image title (or leave empty):',
            ''
          );
          window.wucLastTitle = (title && title.trim()) ? title.trim() : '';
        }

        // Also attempt additionalData (Gutenberg's native way to pass
        // extra form fields). Not always processed, but doesn't hurt.
        if (window.wucLastTitle && payload.additionalData) {
          payload.additionalData.title = window.wucLastTitle;
          payload.additionalData.wuc_custom_title = window.wucLastTitle;
        } else if (window.wucLastTitle) {
          payload.additionalData = {
            title: window.wucLastTitle,
            wuc_custom_title: window.wucLastTitle
          };
        }

        return upload(payload);
      };
    });
  }

  // Layer 2: apiFetch middleware — reads getVal() and appends to FormData
  // getVal() checks: DOM field → window.wucLastTitle → ''
  if (window.wp && wp.apiFetch && wp.apiFetch.use) {
    wp.apiFetch.use(function (options, next) {
      if (options.method === 'POST' || !options.method) {
        var path = options.path || options.url || '';
        if (path.indexOf('wp/v2/media') !== -1) {
          var title = getVal();
          if (title && options.data instanceof FormData) {
            options.data.append('wuc_custom_title', title);
            options.data.append('title', title);
          }
        }
      }
      return next(options);
    });
  }

  // Layer 3: window.fetch wrapper — final fallback at the network level.
  // Catches any POST to wp/v2/media that slipped through Layers 1 & 2.
  // (e.g. if Gutenberg bypasses apiFetch in some code path).
  var origFetch = window.fetch;
  if (origFetch) {
    window.fetch = function (input, init) {
      var url = typeof input === 'string' ? input : (input.url || '');
      if (url.indexOf('wp/v2/media') !== -1 &&
          init && init.body instanceof FormData) {
        var title = getVal();
        if (title) {
          if (!init.body.has('wuc_custom_title')) {
            init.body.append('wuc_custom_title', title);
          }
          if (!init.body.has('title')) {
            init.body.append('title', title);
          }
          window.wucLastTitle = '';  // Clear to prevent re-use
        }
      }
      return origFetch.call(this, input, init);
    };
  }
```

**Why all three layers?** Real-world testing showed that Layers 1+2 sometimes fail depending on WordPress version, Gutenberg plugin, and browser. Layer 3 (fetch wrapper) catches everything at the network level because ALL media uploads — whether they go through apiFetch or directly through fetch — must pass through `window.fetch`.

**Why global storage (window.wucLastTitle) bridges the gap:**
- The `mediaUpload` filter fires BEFORE the apiFetch call
- Between the filter and the apiFetch call, Gutenberg constructs the FormData
- The apiFetch middleware doesn't have access to the prompt result directly
- `window.wucLastTitle` bridges this gap: filter stores it, middleware reads it

**Why `options.additionalData` is NOT always reliable:**
- `additionalData` is supposed to be merged into the FormData by Gutenberg's `uploadMedia()`
- In some WordPress versions/configurations, this field is not processed
- The apiFetch middleware approach is more reliable because it directly modifies the FormData

## Data Flow

### Legacy uploader (Media Library page + Modal)
1. User types title → field in DOM
2. `setInterval` (300ms) syncs value to `wp.Uploader.uploader.settings.multipart_params`
3. User drops/selects file
4. BeforeUpload fires (Layer 2) as backup, sets the value again
5. Plupload sends POST to admin-ajax.php with `wuc_custom_title` in multipart body
6. `$_REQUEST['wuc_custom_title']` available in `wp_handle_upload_prefilter`
7. PHP renames the file using the custom title
8. `add_attachment` fires → saves `_wuc_custom_title` meta
9. `fill_attachment_meta_from_context()` reads meta → sets post_title + alt → deletes meta

### REST API uploader (Gutenberg — with DOM field via media modal)
1. User types title in modal field (the standard wp.media modal, e.g. Featured Image)
2. Gutenberg's uploadMedia() creates FormData with the file blob
3. `wp.apiFetch.use()` middleware fires → appends wuc_custom_title to FormData
4. fetch() sends POST to /wp/v2/media with multipart body
5. WordPress REST handler parses FormData → `$_POST['wuc_custom_title']` is set
6. Same PHP flow as above

### Gutenberg block upload (Image/File block — no DOM field)

#### ✅ Preferred: Post-upload update
1. User clicks "Upload" on an Image block → file picker opens
2. User selects a file → `mediaUpload` filter fires
3. `window.prompt()` asks for title → stored in `window.wucLastTitle`
4. File upload completes normally to /wp/v2/media
5. `onFileChange` fires with the completed attachment (real URL, not blob)
6. JS calls `/wp/v2/media/{id}` REST API with `title` + `alt_text`
7. JS calls `wuc_rename_attachment` AJAX → renames file on disk
8. Attachment now has correct title, alt, and file name

**Why this works:** The upload completes as Gutenberg expects — no interference with FormData construction, no race conditions.

#### ❌ Legacy: Middleware injection
1. User clicks "Upload" on an Image block → file picker opens
2. User selects a file → `mediaUpload` filter fires
3. `window.prompt()` asks for title → stored in `window.wucLastTitle`
4. `apiFetch.use()` middleware appends `wuc_custom_title` to FormData
5. `window.fetch` wrapper catches at network level (backup)
6. **⚠️ In some WordPress versions, steps 4-5 silently fail** — title never reaches server

## Key Differences

| Aspect | Legacy (plupload) | REST API (Gutenberg modal) | Gutenberg blocks (legacy) | Gutenberg blocks (preferred) |\n|--------|-------------------|---------------------------|--------------------------|------------------------------|\n| URL | admin-ajax.php?action=upload-attachment | /wp/v2/media | /wp/v2/media | /wp/v2/media |\n| Transport | Plupload | fetch() via wp.apiFetch | fetch() via wp.apiFetch | fetch() + separate REST call |\n| Field UI | post-upload-ui + JS injection | JS injection into modal | window.prompt() | window.prompt() |\n| Value passing | multipart_params | apiFetch middleware | middleware → fetch | post-upload via REST + AJAX |\n| PHP access | $_REQUEST | $_POST | $_POST | wp_update_post() directly |\n| Reliability | High | Medium | Low (silently fails) | High |

## Pitfalls

1. **plupload does NOT use jQuery.ajax.** `ajaxSend` never fires. Use `multipart_params` on the plupload instance. Three-layer strategy: setInterval + BeforeUpload + wrapper.

2. **FormData.append() vs property assignment.** `options.data.wuc_custom_title = val` silently fails when data is FormData. Always check `instanceof FormData` and use `.append()`. However, **the middleware approach itself is unreliable** — use the post-upload approach instead (see §3b).

3. **Media modal creates its own plupload instance.** The modal's `wp.media.view.UploaderWindow` creates a fresh `wp.Uploader`. Without wrapping the constructor (Layer 3), hooks on the initial `wp.Uploader.uploader` won't catch modal uploads.

4. **Screen filters miss contexts.** Filtering `enqueue_scripts` by screen ID (`upload`, `post`, `page`) misses some modal-invocation contexts (e.g., custom post types, Gutenberg). Load the JS on all admin pages.

5. **`post-upload-ui` only works on upload.php.** For the modal, JS injection is mandatory.

6. **`php://input` is consumed by WordPress.** For multipart uploads, WordPress already parsed the body into `$_POST`. Reading `php://input` returns empty or corrupt data. Read from `$_REQUEST` instead.

7. **Gutenberg's Image block upload has NO intermediate UI.** The file is uploaded immediately after selection. You MUST use `wp.hooks.addFilter('mediaUpload')` + `window.prompt()` to ask for input BEFORE the upload proceeds.

8. **Gutenberg prompt value must survive async gap.** The `mediaUpload` filter and the actual API response run in different microtasks/callbacks. Store the value in `window.wucLastTitle` (a global variable), not just in local scope.

9. **Post-upload AJAX requires nonce + ajaxUrl.** When using the post-upload approach (§3b), the JS needs `ajaxUrl` and `nonce` values. Add them to `wp_localize_script()` — see the `wucRename` pattern in `references/gutenberg-rename-plugin.md`.

10. **onFileChange fires for BOTH blob URLs and real URLs.** The post-upload approach checks `item.url.indexOf('blob:') !== 0` to distinguish upload-in-progress from upload-complete. Without this check, the rename fires on every intermediate state.

11. **Post-upload rename must handle custom block URLs.** After renaming the file, custom blocks (`bm/card`, etc.) that store `imageUrl` as a hardcoded attribute will show broken images. The PHP AJAX handler must call `update_card_block_urls($post_id, $url_map)` — see `references/gutenberg-rename-plugin.md` for the implementation.
