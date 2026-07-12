---
name: wordpress-gutenberg-blocks
description: Build custom WordPress Gutenberg blocks with block.json + render.php, using wp.* globals and sass-only build
category: software-development
triggers:
  - "build a gutenberg block"
  - "create custom block for wordpress"
  - "wp block development"
  - "wordpress block"
  - "wordpress block"
  - "custom wordpress block"
  - "wordpress plugin for blocks"
  - "rename images by heading"
  - "find images by heading"
  - "mass rename images"
  - "gutenberg rename plugin"
  - "custom block image id"
  - "attachment url to postid"
  - "find images by URL"
---

# WordPress Gutenberg Blocks — Custom Development

## Architecture

Use **dynamic blocks** (`block.json` + `render.php` + `save: () => null`):

```
your-plugin/
├── your-plugin.php          # Plugin header + register_block_type()
├── blocks/
│   └── block-name/
│       ├── block.json       # Metadata + attributes + render: file:./render.php
│       ├── render.php       # PHP template — outputs frontend HTML
│       └── slider-init.js   # (optional) frontend scripts
├── src/
│   └── block-name/
│       ├── index.js         # Block registration + edit function (wp.* globals, no imports)
│       └── style.scss       # Styling compiled via sass
├── build/
│   └── block-name/
│       ├── index.js         # (copied from src, no bundling needed)
│       └── style-index.css  # (compiled from scss)
├── build-scripts.js         # Build script (sass + file copy)
└── package.json             # devDeps: sass
```

### block.json — editorScript depends on WP version

#### ✅ WP 6.5+: `editorScript: "file:./index.js"` WORKS

Since WP 6.5 (or possibly 6.4), `"editorScript": "file:./index.js"` in block.json works correctly — WordPress enqueues the script with proper dependencies and timing. The block registers successfully in the editor.

```json
{
  "apiVersion": 3,
  "name": "gbm-template/card",
  "title": "BM Card",
  "style": "file:./style.css",
  "editorStyle": "file:./editor.css",
  "render": "file:./render.php",
  "editorScript": "file:./index.js"
}
```

WordPress auto-generates a script handle from the block name (e.g. `wp-block-gbm-template-card-editor-script`). The `file:` prefix resolves relative to the block.json directory.

**When editorScript works:** plugin-based blocks where `register_block_type()` is called from the main plugin file, WP ≥ 6.4-6.5. The bundler-generated handle doesn't conflict because it's derived from the block name + `-editor-script` suffix.

#### ⚠️ WP < 6.4: editorScript may silently fail

On older WP versions, `editorScript` in block.json enqueues the JS in `<head>` BEFORE the block editor runtime is ready. Block registration silently fails — the script appears in DOM but `registerBlockType` never fires.

**Symptom:** Block is in the registry (visible via `wp blocks list`) but never appears in the inserter or renders in the editor.

**Fix for older WP:** Remove `editorScript`/`editorStyle` from block.json entirely and enqueue manually in the plugin PHP (see next section).

### Plugin PHP — manual enqueue with deps
```php
// In your main plugin file — NOT in block.json
function my_plugin_editor_assets() {
    $blocks = ['card', 'slider', 'tooltip'];
    foreach ($blocks as $name) {
        $js_path = "build/{$name}/index.js";
        wp_enqueue_script(
            "my-{$name}-editor",
            plugins_url($js_path, __FILE__),
            ['wp-blocks', 'wp-block-editor', 'wp-components', 'wp-element', 'wp-i18n'],
            filemtime(__DIR__ . '/' . $js_path),
            true // footer — critical!
        );
    }
}
add_action('enqueue_block_editor_assets', 'my_plugin_editor_assets');
```

### render.php — use `$content`, NOT `<InnerBlocks />`
```php
// ❌ WRONG — this is JSX, not PHP
<div class="bm-card">
  <InnerBlocks />
</div>

// ✅ CORRECT — $content contains rendered InnerBlocks
<div <?php echo get_block_wrapper_attributes(); ?>>
  <div class="bm-card__content">
    <?php echo $content; ?>
  </div>
</div>
```

### JS — use `wp.*` globals, no imports, no build

```js
(function () {
  var el = wp.element.createElement;
  var _a = wp.blockEditor,
      useBlockProps = _a.useBlockProps,
      InspectorControls = _a.InspectorControls,
      InnerBlocks = _a.InnerBlocks;
  var _b = wp.components,
      PanelBody = _b.PanelBody,
      RangeControl = _b.RangeControl,
      ToggleControl = _b.ToggleControl;

  function MyBlockEdit(props) {
    var attributes = props.attributes, setAttributes = props.setAttributes;
    var blockProps = useBlockProps();

    return el(Fragment, null,
      el(InspectorControls, null,
        el(PanelBody, { title: 'Settings' },
          el(RangeControl, { label: 'Count', value: attributes.count,
            onChange: function(v) { setAttributes({ count: v }); },
            min: 1, max: 10 })
        )
      ),
      el('div', blockProps,
        el(InnerBlocks, {
          template: [['core/paragraph', { placeholder: 'Content...' }]],
          templateLock: false
        })
      )
    );
  }

  wp.blocks.registerBlockType('my-plugin/block-name', {
    apiVersion: 3,
    title: 'My Block',
    icon: 'star',
    category: 'design',
    attributes: {
      count: { type: 'number', default: 3 },
    },
    supports: {
      align: true,
      spacing: { padding: true, margin: true },
    },
    edit: MyBlockEdit,
    save: function () { return null; },
  });
})();
```

### Build script (sass-only)
```js
const sass = require('sass');
const fs = require('fs');
const path = require('path');

const blocks = ['card', 'slider', 'tooltip'];
const srcDir = path.resolve(__dirname, 'src');
const buildDir = path.resolve(__dirname, 'build');

blocks.forEach(function(block) {
  fs.mkdirSync(path.join(buildDir, block), { recursive: true });
  // Copy JS (no bundling needed)
  var jsSrc = path.join(srcDir, block, 'index.js');
  if (fs.existsSync(jsSrc))
    fs.copyFileSync(jsSrc, path.join(buildDir, block, 'index.js'));
  // Compile SCSS
  var styleScss = path.join(srcDir, block, 'style.scss');
  if (fs.existsSync(styleScss)) {
    var result = sass.compile(styleScss, { style: 'compressed' });
    fs.writeFileSync(path.join(buildDir, block, 'style-index.css'), result.css);
  }
});
```

## 🧩 Block design patterns

### Card — 3 image modes
```php
// Mode 1: "top" — image above content (standard card)
// Mode 2: "bg-bottom" — image as full background + gradient transparent→opaque
//          from top to bottom. Content pinned to bottom with padding-top.
//   CSS: background: linear-gradient(0deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 100%)
// Mode 3: "bg-left" — image as background + gradient transparent→opaque
//          from left to right. Content container max-width: 70%.
//   CSS: background: linear-gradient(90deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%)
```

### Tooltip — 2 modes
```php
// Mode 1: "details" — <details><summary> + <style> to hide native marker
// Mode 2: "tooltip" — inline-block wrapper, CSS :hover .tooltip__content { display: block }
```

### Swiper.js (recommended — replaces Splide)

**Swiper v11 is the current slider library.** Splide was replaced 26.06.2026 due to double-parse bugs and compatibility issues.

#### CDN dependency

```php
// In plugin PHP — conditional enqueue:
if (has_block('bm/slider')) {
    wp_enqueue_style('swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/css/swiper.min.css', [], '11');
    wp_enqueue_script('swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/swiper.min.js', [], '11', true);
    wp_enqueue_script('bm-slider-init', plugins_url('blocks/slider/slider-init.js', __FILE__), ['swiper'], filemtime(...), true);
}
```

#### render.php — Swiper DOM structure

```php
<?php
$wrapper_attr = get_block_wrapper_attributes();
$swiper_json = htmlspecialchars(json_encode([
    'perPage' => $slides_desktop,
    'gap' => $gap,
    'autoplay' => $autoplay_bool,
    'interval' => $autoplay_speed,
    'arrows' => $arrows_bool,
    'pagination' => $dots_bool,
    'type' => $loop ? 'loop' : 'slide',
    'breakpoints' => [
        1024 => ['perPage' => $slides_tablet],
        640  => ['perPage' => $slides_mobile],
    ],
]), ENT_QUOTES, 'UTF-8');
?>
<div <?php echo $wrapper_attr; ?> data-bm-slider='<?php echo $swiper_json; ?>'>
    <!-- Swiper requires swiper-wrapper as direct child, NOT splide__track -->
    <div class="swiper-wrapper">
        <?php echo $content; ?>
    </div>
</div>
```

Each child inside `swiper-wrapper` gets `swiper-slide` class via frontend JS — you don't need to add it in render.php.

#### Frontend JS — DOM preparation + Swiper init

```js
document.addEventListener('DOMContentLoaded', function () {
    if (typeof Swiper === 'undefined') return;
    document.querySelectorAll('[data-bm-slider]').forEach(function (el) {
        try {
            var options = JSON.parse(el.getAttribute('data-bm-slider'));
            // DOM prep: add swiper-wrapper if missing
            var track = el.querySelector('.swiper-wrapper');
            if (!track) {
                track = document.createElement('div');
                track.className = 'swiper-wrapper';
                while (el.firstChild) track.appendChild(el.firstChild);
                el.appendChild(track);
            }
            // Add swiper-slide class
            track.querySelectorAll(':scope > *').forEach(function (s) {
                s.classList.add('swiper-slide');
            });
            // Config
            var swiperConfig = {
                slidesPerView: options.perPage || 1,
                spaceBetween: parseInt(options.gap) || 16,
                autoplay: options.autoplay ? { delay: options.interval || 3000 } : false,
                pagination: options.pagination !== false ? {
                    el: el.querySelector('.swiper-pagination') || createPagination(el),
                    clickable: true,
                } : false,
                navigation: options.arrows !== false ? {
                    nextEl: el.querySelector('.swiper-button-next') || createNav(el, 'next'),
                    prevEl: el.querySelector('.swiper-button-prev') || createNav(el, 'prev'),
                } : false,
                loop: options.type === 'loop' || true,
                autoHeight: true,
                breakpoints: {}
            };
            // Apply breakpoints from options
            if (options.breakpoints) {
                Object.keys(options.breakpoints).forEach(function (bp) {
                    swiperConfig.breakpoints[bp] = { slidesPerView: options.breakpoints[bp].perPage || 1 };
                });
            }
            el.classList.add('swiper');
            new Swiper(el, swiperConfig);
        } catch (e) { console.warn('BM Slider: error', e); }
    });
});
```

**Why Swiper over Splide:**
- No double-parse bug on data attributes
- Better TypeScript support, larger community
- Built-in responsive breakpoints without class hacks
- `autoHeight: true` works consistently
- Pagination + Navigation elements can be created dynamically

### Splide.js (legacy — use Swiper instead after 26.06.2026)

**Splide was replaced by Swiper v11.** Keep this section only for maintaining existing sites. New implementations must use Swiper (see above).
```php
// Plugin PHP — conditional enqueue:
if (has_block('bm/slider')) {
    wp_enqueue_style('splide', 'https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.4/dist/css/splide.min.css');
    wp_enqueue_script('splide', 'https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.4/dist/js/splide.min.js');
    wp_enqueue_script('my-slider-init', plugins_url('blocks/slider/slider-init.js', __FILE__), ['splide']);
}
```

⚠️ **Splide v4 (4.1.4) — TWO critical rules, both required:**

**Rule 1 — Custom attribute name (`data-bm-slider` over `data-splide-options`):**
Splide's constructor internally calls `el.getAttribute('data-splide-options')` and tries `JSON.parse()` on it. If parsing fails, Splide throws `[splide] Invalid JSON` and aborts. This is a double-parse bug: both your init code AND Splide's constructor parse the same attribute. Use a custom name (e.g. `data-bm-slider`).

**Rule 2 — Root element MUST have class `splide`:**
Splide v4's Elements component queries for `.splide__track` and `.splide__list` INSIDE the root element. Without `class="splide"` on the root, the internal query fails with `[splide] A track/list element is missing.` at Elements.ts:181 — even though `querySelector('.splide__track')` from devtools finds it fine. This is a Splide v4.1.4 quirk.

**Complete fix for both rules:**
```php
// render.php
$wrapper_attr = get_block_wrapper_attributes([
    'class' => 'splide'  // REQUIRED for Splide Elements component to work
]);
$splide_json = htmlspecialchars(json_encode([
    'perPage'      => $slides_desktop,
    'perMove'      => 1,
    'gap'          => $gap . 'px',
    'autoplay'     => $autoplay_bool,
    'interval'     => $autoplay_speed,
    'arrows'       => $arrows_bool,
    'pagination'   => $dots_bool,
    'type'         => $loop ? 'loop' : 'slide',
    'breakpoints'  => [
        1024 => ['perPage' => $slides_tablet],
        640  => ['perPage' => $slides_mobile],
    ],
]), ENT_QUOTES, 'UTF-8');
?>
<div <?php echo $wrapper_attr; ?>
    data-bm-slider='<?php echo $splide_json; ?>'
    <?php echo $height ? 'style="min-height:' . esc_attr($height) . '"' : ''; ?>
>
    <div class="splide__track">
        <div class="splide__list"><?php echo $content; ?></div>
    </div>
</div>
```

```js
// slider-init.js — query by custom attribute, pass parsed object
document.querySelectorAll('[data-bm-slider]').forEach(function(el) {
    if (typeof Splide === 'undefined') return;
    var raw = el.getAttribute('data-bm-slider');
    if (!raw) return;
    try {
        var options = JSON.parse(raw);
        new Splide(el, options).mount();
    } catch (e) {
        console.warn('BM Slider: invalid options', e);
    }
});
```

Key: `data-splide` (no value) is fine as a marker — Splide reads it only for carousel identification. The actual options go into YOUR custom attribute (e.g. `data-bm-slider`), read only by your init script. And the `splide` class goes on the root element via `get_block_wrapper_attributes(['class' => 'splide'])`.

**Diagnostic checklist when Splide won't mount:**
1. ✅ Root element has class `splide`?
2. ✅ `data-splide-options` is NOT on the element? (use custom name)
3. ✅ `.splide__track` exists as child of root?
4. ✅ `.splide__list` exists inside `.splide__track`?
5. ✅ Plugin file permissions are `644` owned by `www-data`?

## 📄 Creating Gutenberg-valid page content via PHP

When you need to create a new page (not edit existing) with Gutenberg blocks programmatically, you can generate the serialized block markup in PHP and insert it via `wp_insert_post()`.

### Serialized block format

Gutenberg stores blocks as HTML comments with JSON attributes. **Critical syntax rule — the space before `-->` is MANDATORY:**

```php
// ✅ VALID — space before -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Title</h3>
<!-- /wp:heading -->

// ❌ INVALID — no space, Gutenberg parser produces freeform/unknown blocks
<!-- wp:heading {"level":3}-->
<h3 class="wp-block-heading">Title</h3>
<!-- /wp:heading -->
```

The pattern `}-->` is rejected by `parse_blocks()` everywhere. Always: `} -->`.

### ⚠️ core/group is a STATIC block — requires HTML wrapper

**This is the #1 gotcha.** Unlike dynamic blocks (`save: () => null`), `core/group` has a `save()` function that outputs its wrapper div. The block comment markers MUST wrap the actual HTML, not just inner block comments:

```php
// ✅ CORRECT — includes <div class="wp-block-group"> wrapper (NO is-layout-grid — that class is added dynamically by WP during render)
// NO wp-block-group__inner-container — that wrapper was removed in WP 6.3+
$content = '<!-- wp:group {"className":"gbm-slider-3","layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group gbm-slider-3">
  <!-- wp:heading {"level":3} -->
  <h3 class="wp-block-heading">Title</h3>
  <!-- /wp:heading -->
  <!-- wp:paragraph -->
  <p>Content</p>
  <!-- /wp:paragraph -->
</div>
<!-- /wp:group -->';

// ❌ WRONG — no HTML wrapper, blocks will be parsed as freeform/unknown
$content = '<!-- wp:group {"layout":{"type":"grid"}} -->
<!-- wp:heading ... --><h3>Title</h3><!-- /wp:heading -->
<!-- /wp:group -->';
```

Without the HTML wrapper, WordPress's `parse_blocks()` treats the content as freeform HTML — the `className`, `layout`, and other attributes from the block comment are ignored, and CSS classes like `gbm-slider-3`, `is-layout-grid`, and `card` never make it to the frontend.

### CSS class application for group wrappers
### CSS class application pattern for groups

The `className` attribute in the block JSON maps to the element's CSS class. **Never** include `style.spacing.padding` as inline styles in the saved HTML — WordPress adds them at render time:
```php
// group_block() helper pattern
function group_block($attrs, $inner_blocks) {
    $json = ' ' . json_encode($attrs, JSON_UNESCAPED_UNICODE);
    $classes = 'wp-block-group';
    if (!empty($attrs['className'])) $classes .= ' ' . $attrs['className'];
    if (!empty($attrs['layout']['type']) && $attrs['layout']['type'] === 'grid')
        $classes .= ' is-layout-grid';

    return "<!-- wp:group{$json} -->\n"
         . '<div class="' . $classes . '">' . "\n"
         . '<div class="wp-block-group__inner-container">' . "\n"
         . $inner_blocks
         . "</div>\n</div>\n"
         . "<!-- /wp:group -->\n\n";
}
```

### Gutenberg block validation: top 3 gotchas (+ debug methodology)

These cause **"This block contains unexpected or invalid content"** in the editor:

1. **Missing `-->` space** — `<!-- wp:block {...}-->` is INVALID; must be `<!-- wp:block {...} -->`. This is the #1 cause of invalid blocks when creating content programmatically.
2. **Missing required CSS classes** — Headings MUST have `class="wp-block-heading"`. Lists MUST have `class="wp-block-list"`. These classes are part of each block save() output — without them the editor shows a validation warning.
3. **Wrong wrapper HTML** — Static blocks (group, columns, buttons, cover, etc.) need EXACTLY the HTML wrapper their save() returns. Do NOT add a `<div class="wp-block-group__inner-container">` wrapper on WP 6.3+ where none is expected.

4. **🚨 Inline `style` in saved HTML causes validation errors** — `style.spacing.padding` is RENDER-TIME only in WP 6.1+, added by PHP `render_block()`. The `save()` function does NOT include inline styles. If you add `style="padding-top:60px;padding-bottom:60px"` to a group wrapper in post_content, the save() produces `<div class="wp-block-group" alignfull>` without the style attr → mismatch → invalid block. **Fix:** only put `className` and `align` in the wrapper HTML. Padding is applied by WordPress automatically.

### 🔍 Debugging "invalid block" errors

When the editor shows "This block contains unexpected or invalid content" — use this systematic approach:

**1. Check if the block is registered**
```php
$registry = WP_Block_Type_Registry::get_instance();
$type = $registry->get_registered('core/accordion-heading');
echo $type ? 'registered' : 'NOT FOUND';
```

**2. Check if it's STATIC (needs save() match) or DYNAMIC (has render_callback)**
```php
echo $type->render_callback ? 'dynamic (render)' : 'STATIC (save)';
```
- **Static blocks** (no `render_callback`) — the stored HTML must EXACTLY match what JS `save()` produces.
- **Dynamic blocks** (`render_callback` exists) — `render_callback` renders the frontend output. BUT Gutenberg's client-side validator STILL compares stored HTML against JS `save()` output. If `save()` returns a wrapper div (not `null`), the stored HTML must match it.

**⚠️ Dynamic blocks with `supports.interactivity: true` — key distinction:**
The `render_callback` (PHP) adds Interactivity API attributes (`data-wp-interactive`, `data-wp-context`). The JS `save()` function does NOT include these. So the stored HTML should NOT have them either. Example from `wp-includes/blocks/accordion.php`:
```php
function render_block_core_accordion($attributes, $content) {
    if (!$content) return $content;
    $p = new WP_HTML_Tag_Processor($content);
    if ($p->next_tag(array('class_name' => 'wp-block-accordion'))) {
        $p->set_attribute('data-wp-interactive', 'core/accordion');
        $p->set_attribute('data-wp-context', '{ "autoclose": ' . $autoclose . ' }');
        $content = $p->get_updated_html();
    }
    return $content;
}
```
✅ **Saved HTML**: `<div class="wp-block-accordion">` (clean, no data attrs)
✅ **Rendered frontend**: `<div data-wp-interactive="core/accordion" data-wp-context="..." class="wp-block-accordion">` (attrs added by render_callback)

**3. For STATIC blocks — check what save() expects**
Look at the `title` attribute's `selector` field — the CSS selector Gutenberg uses to extract content from the HTML:
```php
print_r($type->attributes);
```
**4. Cover block dimRatio mismatch — most common gotcha for WP 7.x**
Cover blocks have `dimRatio: {"type":"number","default":100}` in attributes. The stored HTML must have `has-background-dim-{dimRatio}` class that MATCHES the `dimRatio` attribute in the block comment:
```php
// ✅ VALID — HTML class matches attribute
<!-- wp:cover {"dimRatio":10,"overlayColor":"brand-darker",...} -->
<div class="wp-block-cover"><span class="... has-background-dim-10 ..."></span>...
// ❌ INVALID — dimRatio=10 in comment but class says dim-100 (default)
<!-- wp:cover {"overlayColor":"brand-darker",...} -->  <!-- dimRatio not set → default 100 -->
<div class="wp-block-cover"><span class="... has-background-dim-10 ..."></span>...
```
**Fix:** always set `dimRatio` explicitly when using non-default dim:
```php
$attrs['dimRatio'] = 10; // matching has-background-dim-10
```

Also: `isUserOverlayColor` should be explicitly `true` in block comment attrs for cover blocks using theme overlay colors.

**5. The most common static block gotcha: WRONG save() HTML wrapper**
Each static block has a specific HTML structure. Common mismatches:

| Block | save() expects (simplified) | Common wrong pattern |
|-------|----------------------------|---------------------|
| `core/accordion-heading` | `<div class="..."><button class="...__toggle" ...><span class="...__toggle-title">Text</span></button></div>` | `<h3 class="wp-block-accordion-heading">Text</h3>` |
| `core/group` | `<div class="wp-block-group">` (no inner-container in WP 6.3+) | Missing wrapper or extra inner-container |
| `core/cover` | `<div class="wp-block-cover"><span class="...__background..."></span><div class="...__inner-container"></div></div>` | Malformed span/div nesting |

**6. Server-side check — parse_blocks()**
```bash
docker exec wp-demo php -r '
require "/var/www/html/wp-load.php";
$blocks = parse_blocks(get_post(60)->post_content);
foreach ($blocks as $i => $b) {
    $name = $b["blockName"] ?? "RAW";
    echo "#$i: $name\n";
}
'
```
Entries with `blockName=null` between named blocks are just whitespace/newlines — they are NORMAL and do NOT cause validation errors.

**7. Render fresh block → compare innerHTML with stored**
Create a minimal block and parse it to see what save() produces:
```php
$sample = '<!-- wp:accordion-heading {"title":"Test","level":3} -->
<div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-1"><span class="wp-block-accordion-heading__toggle-title">Test</span></button></div>
<!-- /wp:accordion-heading -->';
$parsed = parse_blocks($sample);
echo json_encode($parsed[0]['innerHTML']);
```
Compare this innerHTML with what's stored in post_content. They must match character-for-character for static blocks.

**8. Fresh insert test — create a test page, read back what WP stored**
```php
$id = wp_insert_post(wp_slash([
    "post_title" => "TEST",
    "post_content" => $block_content,
    "post_status" => "publish",
    "post_type" => "page",
]));
$saved = get_post($id)->post_content;
// Compare with what you inserted — any differences?
echo $saved;
wp_delete_post($id, true); // clean up
```

**⚠️ For dynamic blocks with `render_callback`, find and read the PHP render file** — it shows exactly what HTML the render function expects in `$content`. Example from `wp-includes/blocks/accordion.php`:
```php
function render_block_core_accordion($attributes, $content) {
    if (!$content) return $content; // empty content → empty output
    $p = new WP_HTML_Tag_Processor($content);
    if ($p->next_tag(array('class_name' => 'wp-block-accordion'))) {
        $p->set_attribute('data-wp-interactive', 'core/accordion');
        $p->set_attribute('data-wp-context', '...');
        $content = $p->get_updated_html();
    }
    return $content;
}
```
This tells you: (a) the wrapper `<div class="wp-block-accordion">` MUST be in saved content, (b) `data-wp-interactive` is added by render, NOT save — don't put it in stored HTML, (c) empty content → frontend broken.

**10. Interactive dynamic blocks (`supports.interactivity: true`) — hardest to debug**
`core/accordion` and similar use the Interactivity API. The JS `save()` matches a basic wrapper `<div class="wp-block-accordion">`. The `render_callback` adds Interactivity attrs at render time. Gutenberg validation still compares against `save()`. If the editor still shows invalid despite matching `save()` format, the issue is often:
- Version mismatch between block.json and saved attributes (check `iconPosition`, `showIcon`, `headingLevel` defaults)
- `autoclose` boolean requiring explicit `"autoclose":true` in comment attrs
- Browser cache — force reload editor (Ctrl+F5)

### 9. Full rebuild as last resort
When multiple blocks have cascading validation issues and in-place fixes compound problems:
- Extract ALL content from post_content
- Rewrite each block with the correct save() HTML
- Replace the entire post_content via `wp_update_post()` with `wp_slash()`
- Verify with `parse_blocks()` and in the editor

### Cover block dimRatio quick-reference

| HTML class | Attribute needed | Visual effect |
|-----------|-----------------|---------------|
| `has-background-dim-100` | None (default 100) | Fully dark overlay |
| `has-background-dim-10` | `"dimRatio":10` | 10% overlay (subtle) |

**Rule:** if the HTML has `has-background-dim-N` where N != 100, the block comment MUST have `"dimRatio":N`. Otherwise Gutenberg sees dim-10 in HTML but default dimRatio=100 from the comment → mismatch → invalid.

### Standard blocks reference

| `core/accordion` | No | Needs `<div class="wp-block-accordion">` | `wp-block-accordion` |
| | | ⚠️ DYNAMIC block with `supports.interactivity: true`. `save()` returns wrapper div. `render_callback` (in `wp-includes/blocks/accordion.php`) adds `data-wp-interactive` + `data-wp-context` at render time. Saved content must NOT have these data attrs. | |
| `core/accordion-item` | No | Needs `<div class="wp-block-accordion-item">` | `wp-block-accordion-item` |
| `core/accordion-heading` | No | **CRITICAL**: `<div class="wp-block-..."><button class="...__toggle" aria-expanded="false" id="accordion-N"><span class="...__toggle-title">Title</span></button></div>` | `wp-block-accordion-heading`, `wp-block-accordion-heading__toggle`, `wp-block-accordion-heading__toggle-title` |
| `core/accordion-panel` | No | Needs `<div class="wp-block-accordion-panel">` | `wp-block-accordion-panel` |
| `core/heading` | No | No — self-contained `<hN>` tag | `wp-block-heading` (always required!) |
| `core/paragraph` | No | No — self-contained `<p>` tag | none required |
| `core/list` | No | No — self-contained `<ul>/<ol>` | `wp-block-list` (always required!) |
| `core/group` | No | **YES** — needs `<div class="wp-block-group">` | `wp-block-group` + any className attrs |
| `core/columns` | No | **YES** — needs `<div class="wp-block-columns">` | `wp-block-columns` |
| `core/column` | No | **YES** — needs `<div class="wp-block-column">` | `wp-block-column` |
| `core/buttons` | No | **YES** — needs `<div class="wp-block-buttons">` | `wp-block-buttons` |
| `core/button` | No | Needs `<div class="wp-block-button"><a class="wp-block-button__link">` | `wp-block-button`, `wp-block-button__link` |
| `core/cover` | No | Needs `<div class="wp-block-cover">` with children | `wp-block-cover` |
| `core/quote` | No | Needs `<blockquote class="wp-block-quote">` | `wp-block-quote` |
| `core/details` | No | Needs `<details class="wp-block-details"><summary>` | `wp-block-details` |
| `core/image` | No | Needs `<figure class="wp-block-image"><img>` | `wp-block-image` |
| `core/separator` | Yes | Self-closing | `wp-block-separator` |

### Attributes format

Always use `json_encode()` with `JSON_UNESCAPED_UNICODE` for attribute values:
```php
// ✅ Correct
$json = ' ' . json_encode(['className' => 'card', 'level' => 3], JSON_UNESCAPED_UNICODE);

// Result: {"className":"card","level":3}
```

### Block helpers pattern (production-ready)

```php
function _esc($s) { return htmlspecialchars($s, ENT_QUOTES | ENT_HTML5, 'UTF-8'); }

function h($text, $level = 2, $className = '') {
    $attrs = [];
    if ($level !== 2) $attrs['level'] = $level;
    if ($className) $attrs['className'] = $className;
    $json = $attrs ? ' ' . json_encode($attrs, JSON_UNESCAPED_UNICODE) : '';
    $cls = $className ? ' class="' . $className . '"' : '';
    $t = _esc($text);
    return "<!-- wp:heading{$json} -->\n<h{$level}{$cls}>{$t}</h{$level}>\n<!-- /wp:heading -->\n\n";
}

function p($text, $className = '') {
    $attrs = $className ? ['className' => $className] : [];
    $json = $attrs ? ' ' . json_encode($attrs, JSON_UNESCAPED_UNICODE) : '';
    $cls = $className ? ' class="' . $className . '"' : '';
    $t = _esc($text);
    return "<!-- wp:paragraph{$json} -->\n<p{$cls}>{$t}</p>\n<!-- /wp:paragraph -->\n\n";
}
```

### 🚨 Pitfall: function name conflicts with WordPress

WordPress defines many global functions. These WILL conflict:
- `_e()` — WordPress translation function (in `wp-includes/l10n.php`). Use `_esc()` or `_h()` instead.
- `esc_html()` — WordPress formatting function (in `wp-includes/formatting.php`). Use `_esc()` or `esc_attr()`.

### Creating the page — do NOT use wp_slash()

```php
require_once '/var/www/html/wp-load.php';

// Do NOT use wp_slash() here — wp_insert_post() handles slashing internally.
// Double-slashing (wp_slash on already-slashed data) breaks block comment parsing
// and causes Gutenberg to show "This block contains unexpected or invalid content".
$post_id = wp_insert_post([
    'post_title'   => 'Page Title',
    'post_name'    => 'page-slug',
    'post_content' => $content,
    'post_status'  => 'publish',
    'post_type'    => 'page',
    'post_author'  => 1,
]);
```

### Freeform blocks from parse_blocks() are NORMAL

`parse_blocks()` always returns freeform (blockName=null) blocks for whitespace/newlines BETWEEN block comment markers. An empty freeform with `contentLen=0` is normal and does NOT cause Gutenberg validation errors. For comparison, the existing front page on this project has 32 freeform out of 65 total blocks (~50%). Do NOT try to eliminate them — trimming trailing whitespace just changes the count but standard whitespace between sections will always produce some freeform entries.

### Safety: NEW page vs EXISTING page

- ✅ **Creating a NEW page** via `wp_insert_post()` is safe — no existing content can be lost
- ❌ **Editing existing content** via `wp_update_post()` is dangerous — see CRITICAL warning below about full-content replacement
- Always backup DB before any page creation: run PHP backup script inside container before creating

## 🧪 Testing blocks

### Via PHP CLI
```bash
docker exec wp-demo php -r '
require "/var/www/html/wp-load.php";
do_action("init");

// Check registration
$r = WP_Block_Type_Registry::get_instance()->get_all_registered();
foreach ($r as $n => $t) {
    if (strpos($n, "bm/") === 0) echo "OK: $n\n";
}

// Render a block
$block = WP_Block_Type_Registry::get_instance()->get_registered("bm/card");
$result = call_user_func($block->render_callback,
    ["imageMode"=>"top"],
    "<p>test</p>",
    new WP_Block(["blockName"=>"bm/card","attrs"=>[]])
);
echo $result;
'
```

### Via wp-cli (create test page)
```bash
docker exec wp-demo wp post create \
  --post_type=page --post_title="Test" --post_status=publish \
  --post_content='<!-- wp:bm/card {"shadow":true} /-->'

# Note: wp-cli may create the post before rewrite rules are flushed.
# The canonical URL (?page_id=N) always works even if the slug 404s.
# Run `wp rewrite flush` after creating pages to fix custom slugs.
```

### Via wp-cli (update existing)
```bash
docker exec wp-demo wp post update 24 \
  --post_content="$(cat /tmp/content.txt)"
```

## 🚨 Pitfalls

### 🚨 PHP heredoc inside `sh -c` — $variables get consumed by shell

When using `ssh ... docker exec ... sh -c 'cat > file <<EOF...EOF'`, bash interprets PHP `$variable` as shell variables and strips them, leaving empty strings:

```bash
# ❌ WRONG — all $css_path, $js_path etc. become empty strings
ssh root@HOST "docker exec wp-demo sh -c 'cat >> plugin.php << PHPDBG
\$css_path = GBM_PLUGIN_DIR . \"assets/frontend.css\";
PHPDBG'"

# ✅ CORRECT — write to local file, pipe through SSH
cat /tmp/enqueue-code.php | ssh root@HOST \
  "docker exec -i wp-demo sh -c 'cat >> /var/www/html/wp-content/plugins/plugin/plugin.php'"

# ✅ ALSO CORRECT — escape every single $ (tedious but works for small blocks)
ssh root@HOST "docker exec wp-demo sh -c 'cat >> file.php << EOF
\\\$var = \"hello\";  # triple-escaped
EOF'"
```

**Always prefer piping local files over heredocs when the content has PHP variables.**

**Splide v4's constructor ALSO reads `data-splide-options` from the element and tries to JSON.parse() it.** This causes `[splide] Invalid JSON` to throw even when the JSON in the attribute is perfectly valid (and your own `JSON.parse()` succeeds). The error is from Splide's internal read, not from yours.

- **Symptom:** Three identical `[splide] Invalid JSON` console errors (one per slider) — `JSON.parse` works in dev console but `new Splide(el)` throws.
- **Workaround detection:** Even removing the `data-splide-options` attribute from the DOM doesn't help if the element was created by WordPress (the Splide constructor finds some residual state).
- **Permanent fix:** NEVER use `data-splide-options` as the attribute name. Use any other name (e.g. `data-bm-slider`). Only your init script reads it; Splide never sees it.
- **Also applies to `data-splide` with a value** — Splide v4 only reads `data-splide-options` specifically, so the bare `data-splide` boolean attribute (no value) is safe as a marker.

```diff
- data-splide-options='{...}'
+ data-bm-slider='{...}'
```

### 1. render.php uses PHP, not JSX
`<InnerBlocks />` does NOT exist in PHP. The inner block content is available as `$content`. Always echo `$content` where you want children to appear.

### 2. JSON in HTML attributes
Use `htmlspecialchars(json_encode($data), ENT_QUOTES, 'UTF-8')` to safely embed JSON in HTML attributes. Do NOT manually build JSON strings with string concatenation — quotes will break.

```php
// ✅ Correct
'<div data-options=' . htmlspecialchars(json_encode($options), ENT_QUOTES, 'UTF-8') . '>'

// ❌ Wrong — quotes will conflict with HTML attribute delimiters
'<div data-options="{"key":"value"}">'
```

### 3. File permissions after deploy
After copying plugin files to a Docker WordPress container:
```bash
docker exec <container> chown -R www-data:www-data /var/www/html/wp-content/plugins/your-plugin
docker exec <container> find /var/www/html/wp-content/plugins/your-plugin -type f -exec chmod 644 {} \;
docker exec <container> find /var/www/html/wp-content/plugins/your-plugin -type d -exec chmod 755 {} \;
```
Files uploaded via `tar | ssh` get uid 10000:10000 which Apache's www-data cannot read → blocks silently fail.

### 4. WP REST API requires Application Passwords
Regular password does NOT work for Basic Auth with WP REST API. Generate one:
```bash
wp user application-password create admin my-app --porcelain
```
Use `admin:<app-password>` as the Basic Auth credentials.

### 5. Avoid wp-scripts for simple blocks
`@wordpress/scripts` downloads ~1500 packages (webpack, babel, etc.) and takes 2+ minutes to install. For blocks using `wp.*` globals, use sass-only (2 packages, ~20s install).

### ⚠️🚨 CRITICAL: Never replace full page content to edit one section

**Never use `wp post update --post_content` to edit a single section of a page.** This replaces the ENTIRE post content. If the content contains Gutenberg block markup (comments like `<!-- wp:cover ... -->`), the old content is gone — there's no undo.

#### The disaster pattern
```bash
# ❌ WRONG — this destroys ALL other sections
wp post update 123 --post_content="<!-- wp:cover ... new hero only ... --><!-- /wp:cover -->"

# Result: page now has ONLY the new hero. All other sections gone.
```

#### How it happens
1. User asks "fix the Hero section" 
2. You write a new Hero block as Gutenberg HTML
3. You call `wp post update --post_content="$(new_hero)"` — replacing the ENTIRE page
4. All other sections (cards, sliders, galleries, forms) are permanently deleted
5. There's no `--append` flag. WP revisions may save you, but not always

#### ✅ Correct approach — four options

**Option A: Save current content first, then insert into it**
```bash
# 1. Save current content to a file
wp post get 87 --field=post_content > /tmp/current-content.html

# 2. Save your new section to a file  
cat > /tmp/new-hero.html << 'BLOCK'
<!-- wp:cover ... -->...<!-- /wp:cover -->
BLOCK

# 3. Insert using awk (after first <!-- /wp:cover --> for example)
NEW_CONTENT=$(awk -v insert="$(cat /tmp/new-hero.html)" \
  '/<!-- \/wp:cover -->/ && !done {print; print insert; done=1; next} {print}' \
  /tmp/current-content.html)
echo "$NEW_CONTENT" | docker exec -i wp-demo sh -c 'cat > /tmp/merged.html'

# 4. Update from the merged file
docker exec wp-demo sh -c 'wp post update 87 --post_content="$(cat /tmp/merged.html)"'
```

**Option B: WP-CLI with file (prevent shell mangling)**
```bash
# Write content to a file INSIDE the container
cat /tmp/new-content.html | docker exec -i wp-demo sh -c 'cat > /tmp/content.html'

# Update from the file
docker exec wp-demo sh -c 'wp post update 87 --post_content="$(cat /tmp/content.html)"'
```

**Option C: REST API PATCH (for single-field updates)**
```bash
# Create application password first:
wp user application-password create admin api --porcelain
# Output: abc123def456

# PATCH via REST (only updates the content field):
curl -X PATCH http://localhost/wp-json/wp/v2/pages/87 \
  -H "Content-Type: application/json" \
  -H "Authorization: Basic $(echo -n 'admin:abc123def456' | base64)" \
  -d '{"content": "<!-- wp:paragraph --><p>New content</p><!-- /wp:paragraph -->"}'
```

**Option D: Edit in the WordPress admin** — for small text changes, just tell the user to edit in the Gutenberg editor.
#### Recovery if you DID overwrite — WP Revisions

```bash
# 1. Find revisions of the damaged post
wp post list --post_type=revision --post_parent=87 --format=table --fields=ID,post_date

# 2. Save the revision content
wp post get 92 --field=post_content > /tmp/revision-content.html

# 3. Restore from revision
docker exec wp-demo sh -c 'wp post update 87 --post_content="$(cat /tmp/revision-content.html)"'
```

**Always check content length before and after:**
```bash
# BEFORE edit — save size
docker exec wp-demo wp post get $POST_ID --field=post_content | wc -c

# AFTER edit — immediately verify (should be CLOSE to before, not drastically smaller!)
docker exec wp-demo wp post get $POST_ID --field=post_content | wc -c
```

**Prevention workflow for any content edit:**
1. Save current content: `wp post get $ID --field=post_content > /tmp/backup.html`
2. Save your new section to a separate file
3. Use awk to INSERT (not replace): find a unique marker, insert new content
4. Update from merged file
5. Immediately verify size hasn't dropped

**Root cause:** You used a sledgehammer (`--post_content` replaces ALL) when you needed a scalpel (edit one block). Gutenberg stores ALL blocks as a single serialized string — there is no partial update API in WP-CLI. Always save a backup first.

### 6. ❗ editorScript in block.json silently fails

Putting `"editorScript": "file:../../build/block/index.js"` in block.json **seems** correct but blocks never appear in the editor.  
Cause: WordPress enqueues the script in `<head>` as a synchronous `<script>` tag, but the block editor JS runtime (wp‑blocks, wp‑block‑editor, etc.) isn't ready yet. The script runs immediately and `registerBlockType()` is called before the registry accepts it — no error, no block.

**Fix:** Remove `editorScript`/`editorStyle` from block.json entirely. Register and enqueue manually via `enqueue_block_editor_assets` with explicit dependency array:

```php
add_action('enqueue_block_editor_assets', function () {
    wp_enqueue_script(
        'my-plugin-editor',
        plugins_url('build/block/index.js', __FILE__),
        ['wp-blocks', 'wp-block-editor', 'wp-components', 'wp-element', 'wp-i18n'],
        filemtime(__DIR__ . '/build/block/index.js'),
        true // load in footer — critical!
    );
});
```

The `true` (load in footer) and explicit deps are what make it work — the script runs after all its deps are loaded.

### 7. Dynamic blocks don't require `save`
When `save` returns `null`, WordPress stores only the block attributes in the database. The `render.php` generates HTML on-the-fly. This means:
- Changing `render.php` updates ALL existing instances
- No block validation errors when markup changes
- `$content` contains the rendered InnerBlocks or empty string for self-closing blocks

### 8. ❗ Gutenberg media upload JS needs wp-hooks + wp-api-fetch deps

When enqueuing JS that intercepts Gutenberg's `mediaUpload` filter or adds `apiFetch.use()` middleware, `['jquery']` is NOT enough:

```php
// ❌ WRONG — wp.hooks and wp.apiFetch not guaranteed available
wp_enqueue_script('my-field', ..., ['jquery'], ..., true);

// ✅ CORRECT — explicit Gutenberg package deps
wp_enqueue_script('my-field', ...,
    ['jquery', 'wp-hooks', 'wp-api-fetch', 'wp-media-utils'],
    ..., true);
```

Without `wp-hooks` as a dep, `wp.hooks.addFilter('mediaUpload', ...)` runs against an undefined object and silently fails. Without `wp-api-fetch`, the `apiFetch.use()` middleware never registers. WordPress registers these handles for all core packages — they are always valid dependency names regardless of whether the block editor is active.

**Note on Gutenberg upload reliability:** The `apiFetch.use()` + `window.fetch` middleware approach (below) is documented for reference but may silently fail in some WordPress/Gutenberg versions — the title is never received by the server and gets overwritten by the post title. **The reliable approach is post-upload update:** let the upload complete normally, then update attachment title/alt via REST API + rename file via AJAX. See `references/gutenberg-rename-plugin.md` § \"post-upload\" for the working implementation.

**Legacy triple-layer Gutenberg upload intercept (less reliable):**\n1. `wp.hooks.addFilter('mediaUpload')` — prompt user, store in `window.wucLastTitle`\n2. `wp.apiFetch.use()` middleware — inject stored title into FormData before POST\n3. `window.fetch` wrapper — network-level catch for any POST to /wp/v2/media\n\n**Debugging checklist when Gutenberg media hooks don't fire:**
1. ✅ Browser console: `typeof wp.hooks` → must be `'object'`
2. ✅ Browser console: `typeof wp.apiFetch` → must be `'function'`  
3. ✅ Script's `<script>` tag appears AFTER wp-api-fetch, wp-hooks in DOM
4. ✅ `wp.hooks.addFilter('mediaUpload', ...)` is called — wrap in try/catch
5. ✅ `window.wucLastTitle` is set BEFORE `apiFetch.use()` middleware fires
6. ✅ `options.data` is FormData (use `.append()`, not property assignment)

## 🔴 WordPress 500 error debugging (Docker)

When a specific page returns 500 but others work:

1. **Check file permissions** — `docker exec wp-demo stat <block-render.php>` — must be `644`, owned by `www-data`
2. **Check Apache stderr**: `docker exec wp-demo sh -c "cat /proc/1/fd/2 2>/dev/null" | tail -3`
3. **Check wp-config.php corruption**: `awk 'END{print NR": "$0}' wp-config.php` — must end with `require_once ABSPATH . 'wp-settings.php'`
4. **Enable WP_DEBUG**: `echo "define('WP_DEBUG', true); define('WP_DEBUG_DISPLAY', true);" >> wp-config.php`
5. **Clear fatal error cache**: visit the broken page or restart the container: `docker restart wp-demo`
6. **Fix corrupted wp-config.php**: `sed -i '$d' wp-config.php` to remove the last line (broken `define(...)`)

## ⚠️ WordPress file permissions — system-wide

After any `scp`/`tar` deploy to a Docker WordPress container:

```bash
# Fix ALL wp-content directories (not just plugins)
docker exec wp-demo chown -R www-data:www-data \
  /var/www/html/wp-content/uploads \
  /var/www/html/wp-content/upgrade \
  /var/www/html/wp-content/languages

# Fix all files in the site
docker exec wp-demo find /var/www/html -type f -exec chmod 644 \;
docker exec wp-demo find /var/www/html -type d -exec chmod 755 \;
```

Files sent via `scp` get uid from the source container (e.g. `10000:10000` for `hermes` user). Apache runs as `www-data` and CANNOT read files owned by other users — PHP silently fails with a 500 error. The fix is `chown www-data:www-data` on every file that Apache needs to read.

**Root cause:** WordPress Docker image creates `uploads/`, `upgrade/`, and `languages/` directories owned by `root:root`, but PHP runs as `www-data`. Without `chown`, media uploads fail ("Unable to move file"), auto-updates fail ("Could not create directory"), and translation updates fail.

## 🧩 Media uploader custom field

See `references/media-uploader-custom-field.md` for full implementation.

**Key pitfalls (see reference for full implementation):**

1. **plupload does NOT use jQuery.ajax.** `ajaxSend` never fires. Use a three-layer strategy: (a) `setInterval` polling to continuously sync value to `multipart_params`, (b) `BeforeUpload` event on the plupload instance, (c) wrap `wp.Uploader` constructor to auto-hook every new instance (media modal creates its own uploader).

2. **Gutenberg's MediaUpload component uses its own upload flow** — not the standard `wp.media` modal. The JS-injected DOM field does NOT appear in Gutenberg's Image/File block upload dialogs. You need TWO Gutenberg-specific mechanisms:
   - `wp.hooks.addFilter('mediaUpload')` to intercept the upload and prompt for a title
   - `wp.apiFetch.use()` middleware to append the value to the FormData sent to `/wp/v2/media`

3. **Global value storage bridges Gutenberg's prompt → apiFetch.** In the `mediaUpload` filter, store the prompt result in `window.wucLastTitle`. The `apiFetch.use()` middleware reads from this global — `getVal()` checks both the DOM field and `window.wucLastTitle`.

4. **For Gutenberg, there is NO DOM field for the user to type into.** The file is uploaded as soon as it's selected from the file picker. Use `window.prompt()` inside the `mediaUpload` filter to ask for the title before the upload proceeds.

5. **`options.additionalData` in `mediaUpload` filter is NOT always reliable.** The safest approach: store the value in a global (`window.wucLastTitle`), and let `apiFetch.use()` middleware append it to the FormData with `.append()`.

2. **FormData.append() vs property assignment.** `options.data.wuc_custom_title = val` silently fails when data is FormData. Always check `instanceof FormData` and use `.append()`.

3. **Media modal creates its own plupload instance.** Without wrapping `wp.Uploader` constructor, hooks on the initial uploader instance won't catch modal uploads.

4. **Screen filters miss contexts.** Load the JS on ALL admin pages — `post-upload-ui` only works on upload.php.

5. **`php://input` is consumed by WordPress** before your filter runs. Read from `$_REQUEST` instead.

6. **`setInterval` (300ms) is the most reliable sync mechanism** — plupload uploads start too fast for event-based hooks in some browsers. The value is always present in `multipart_params` when the HTTP request fires.

### 🧩 GBlocks Block Modes — система режимов блоков

Плагин `gblocks-block-modes` добавляет **SelectControl** (выпадающий список) в инспектор блоков для переключения между режимами. До 29.06.2026 использовался RadioControl — переведено на SelectControl для компактности UI. Каждый режим = CSS класс `gbm-*` на контейнере блока.

### Архитектура

**Таблица в БД:** `wp_gblocks_block_modes` — хранит конфигурацию режимов.

| Поле | Тип | Пример |
|------|-----|--------|
| `id` | bigint AUTO_INCREMENT | 1 |
| `block_name` | varchar(191) | `core/group-grid`, `core/gallery`, `core/quote`, `global/all` |
| `control_label` | varchar(191) | `Режим сетки`, `Режим галереи` |
| `option_label` | varchar(191) | `Горизонтальный скролл` |
| `option_class` | varchar(191) | `gbm-scroll` |
| `sort_order` | int | 10 |
| `is_active` | tinyint | 1 |

**Специальные block_name:**
- `core/group-grid` — для групп с layout=grid (авто-определяется в редакторе)
- `global/all` — режимы для ВСЕХ блоков (gbm-hide-mob, etc.)

### Конфигурация по умолчанию (14 режимов)

| id | block_name | option_label | option_class | sort_order |
|----|-----------|-------------|-------------|-----------|
| 1 | core/group-grid | 2 в ряд | `gbm-grid-2-mob` | 10 |
| 2 | core/group-grid | Слайдер только на мобильном | `gbm-slider-mob` | 20 |
| 3 | core/group-grid | Слайдер всегда | `gbm-slider` | 30 |
| 4 | global/all | Скрыть на мобильных | `gbm-hide-mob` | 40 |
| 5 | core/gallery | Горизонтальный скролл | `gbm-scroll` | 8 |
| 6 | core/gallery | Слайдер на всех устройствах | `gbm-slider` | 20 |
| 7 | core/gallery | Слайдер только на мобильном | `gbm-slider-mob` | 30 |
| 8 | core/group-grid | Горизонтальный скролл | `gbm-scroll` | 12 |
| 9 | core/group-grid | Горизонтальный скролл мини | `gbm-scroll-sm` | 14 |
| 10 | core/group-grid | Слайдер десктоп 2 слайда | `gbm-slider-2` | 25 |
| 11 | core/group-grid | Слайдер десктоп 3 слайда | `gbm-slider-3` | 26 |
| 12 | core/gallery | Слайдер десктоп 3 слайда | `gbm-slider-3` | 22 |
| 13 | core/gallery | Слайдер десктоп 2 слайда | `gbm-slider-2` | 24 |
| 14 | core/quote | Цитата с акцентом | `gbm-quote-accent` | 10 |

### Legacy class → GBM migration map

Если в БД остались старые классы (после обновления плагина), функция `gbm_migrate_legacy_mode_names()` конвертирует их:

| Старый класс | Новый класс | Описание |
|---|---|---|
| `slider-mini` | `gbm-scroll-sm` | Горизонтальный скролл мини |
| `mobile-stack-2` | `gbm-grid-2-mob` | 2 в ряд |
| `slider-mobile` | `gbm-slider-mob` | Слайдер только на мобильном |
| `slider-all` | `gbm-slider` | Слайдер всегда |
| `mobile-hide` | `gbm-hide-mob` | Скрыть на мобильных |
| `scroll-row` | `gbm-scroll` | Горизонтальный скролл |
| `scroll-row-mini` | `gbm-scroll-sm` | Горизонтальный скролл мини |
| `slider-pc-2` | `gbm-slider-2` | Слайдер десктоп 2 слайда |
| `slider-pc-3` | `gbm-slider-3` | Слайдер десктоп 3 слайда |
| `quote-accent` | `gbm-quote-accent` | Цитата с акцентом |

### editor_script: register_block_type() second parameter vs block.json

При регистрации блока через плагин, editor script нужно подключать через второй параметр `register_block_type()`, а НЕ через `"editorScript"` в block.json:

```php
function bm_blocks_register() {
    // 1. Register editor script FIRST
    wp_register_script(
        "bm-card-editor",
        plugins_url("blocks/gbm-card/index.js", __FILE__),
        ["wp-blocks", "wp-element", "wp-block-editor", "wp-components", "wp-i18n", "wp-data"],
        filemtime(__DIR__ . "/blocks/gbm-card/index.js"),
        true
    );

    // 2. Register block with editor_script in second parameter
    register_block_type(__DIR__ . "/blocks/gbm-card", array(
        "editor_script" => "bm-card-editor",
    ));
}
add_action("init", "bm_blocks_register");
```

⚠️ Если устанавливать `$block_type->editor_script` в хуке `enqueue_block_editor_assets` — это СЛИШКОМ ПОЗДНО. WordPress уже обработал editor_script к этому моменту. Устанавливать нужно сразу в `init`.

### 🚨 Duplicate prevention: gbm_seed_default_modes()

`gbm_seed_default_modes()` использует `$wpdb->replace()`, который удаляет и вставляет заново. Если функция вызывается при каждом `admin_init` — это может создать дубликаты строк при конкурентных запросах.

**Фикс — проверять существование перед вставкой:**

```php
function gbm_seed_default_modes() {
    global $wpdb;
    $table_name = gbm_get_table_name();
    foreach ( gbm_get_default_modes() as $row ) {
        $exists = $wpdb->get_var( $wpdb->prepare(
            "SELECT COUNT(*) FROM {$table_name} WHERE block_name = %s AND option_class = %s",
            $row['block_name'],
            $row['option_class']
        ) );
        if ( ! $exists ) {
            $wpdb->insert( $table_name, $row, array( '%s', '%s', '%s', '%s', '%d', '%d' ) );
        }
    }
}
```

Также строки в таблице могут задублироваться, если старые записи не были удалены перед добавлением новых. Очистка: `DELETE FROM wp_gblocks_block_modes WHERE option_class IN ('slider-mobile','slider-all','mobile-hide','scroll-row','scroll-row-mini','slider-pc-2','slider-pc-3','quote-accent','mobile-stack-2')`.

### Frontend CSS — gbm-* классы

Все режимы работают через CSS классы. Файл `assets/frontend.css` в плагине gblocks-block-modes:

```css
/* GRID: 2 в ряд — ТОЛЬКО НА МОБИЛЬНЫХ */
@media (max-width: 781px) {
    .gbm-grid-2 {
        display: grid !important;
        grid-template-columns: repeat(2, 1fr) !important;
        gap: var(--wp--style--block-gap, 1rem);
    }
}

/* SCROLL: горизонтальный, только мобильные (max-width:781px) */
@media (max-width: 781px) {
    .gbm-scroll, .gbm-scroll-sm {
        display: flex !important;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
        -webkit-overflow-scrolling: touch;
        scroll-snap-type: x mandatory;
        gap: 1rem;
        padding-bottom: 1rem;
        grid-template-columns: none !important;
    }
    .gbm-scroll > *  { flex: 0 0 auto; width: 75%; scroll-snap-align: start; }
    .gbm-scroll-sm > * { flex: 0 0 auto; width: 40%; scroll-snap-align: start; }
    .gbm-scroll::-webkit-scrollbar,
    .gbm-scroll-sm::-webkit-scrollbar { display: none; }
    .gbm-scroll, .gbm-scroll-sm { scrollbar-width: none; }
}

/* HIDE ON MOBILE */
@media (max-width: 781px) {
    .gbm-hide-mob { display: none !important; }
}

/* QUOTE ACCENT */
.wp-block-quote.gbm-quote-accent {
    border-left: 4px solid var(--wp--preset--color--accent, #007cba);
    background: var(--wp--preset--color--accent-subtle, #f0f6fc);
    padding: 1.5rem 2rem;
    border-radius: 8px;
}

/* SLIDER — Swiper container */
.gbm-slider.swiper, .gbm-slider-mob.swiper,
.gbm-slider-2.swiper, .gbm-slider-3.swiper {
    overflow: hidden;
    padding-bottom: 2.5rem; /* space for pagination */
}
```

### Frontend JS — Swiper initialization for slider classes

Файл `assets/frontend.js` инициализирует Swiper на блоках с классами `gbm-slider*`:

- **gbm-slider** — 1 слайд на всех устройствах
- **gbm-slider-2** — 2 слайда на десктопе, 1 на мобильном
- **gbm-slider-3** — 3 слайда на десктопе, 1 на мобильном
- **gbm-slider-mob** — Swiper ТОЛЬКО на мобильных (< 781px). На десктопе — нормальный вид (grid/layout). Ресайз-слушатель пересоздаёт/уничтожает Swiper при изменении ширины.

```js
// Полный код — см. assets/frontend.js в плагине.
// Ключевые моменты:
function prepareSwiperDOM(el) {
    var wrapper = document.createElement('div');
    wrapper.className = 'swiper-wrapper';
    while (el.firstChild) wrapper.appendChild(el.firstChild);
    el.appendChild(wrapper);
    // Add swiper-slide to children
    for (var i = 0; i < wrapper.children.length; i++)
        wrapper.children[i].classList.add('swiper-slide');
}

function getSwiperConfig(el) {
    if (el.classList.contains('gbm-slider'))
        return { slidesPerView: 1 };
    if (el.classList.contains('gbm-slider-2'))
        return { slidesPerView: 2, breakpoints: { 781: { slidesPerView: 1 } } };
    if (el.classList.contains('gbm-slider-3'))
        return { slidesPerView: 3, breakpoints: { 781: { slidesPerView: 1 } } };
    if (el.classList.contains('gbm-slider-mob') && window.innerWidth < 781)
        return { slidesPerView: 1 };
    return null; // don't init
}
```

### Питфоллы GBlocks

1. **`gbm-slider-mob` и ресайз:** При растягивании окна с мобильного на десктоп Swiper нужно уничтожить и восстановить DOM. Просто destroy оставляет DOM-мусор. Функция `handleResize()` пересоздаёт элементы при каждом переходе через breakpoint.

3. **`gbm-grid-2` — mobile-only, not desktop-to-mobile.** `gbm-grid-2` должен переключать ЛЮБУЮ сетку в 2 колонки ТОЛЬКО на мобильных. На десктопе класс ничего не делает — блок остаётся в исходной сетке (сколько колонок задано в layout). **Неверно:** ставить `display:grid !important` без `@media`. <br>**Правильно:** `@media (max-width: 781px) { .gbm-grid-2 { grid-template-columns: repeat(2, 1fr) !important; } }`

4. **Очерёдность селектов:** Режимы для core/group-grid показываются только если группе установлен layout=grid. Классы `gbm-grid-2`, `gbm-scroll` и т.д. переопределяют grid-template-columns — важно order в CSS.

5. **PHP heredoc + $variables:** В heredoc с одинарными кавычками ('EOF') PHP переменные НЕ интерполируются. Но если обёрнуто в `sh -c`, то оболочка съедает `$var`. Для деплоя используй cat pipe с локального файла, а не heredoc внутри docker exec.

6. **Class names migration:** Старые классы (mobile-stack-2, slider-all, scroll-row, etc.) заменены на `gbm-*`. Функция `gbm_migrate_legacy_mode_names()` преобразует legacy class → gbm class при активации плагина.

### Adding inspector controls to specific blocks

Use `editor.BlockEdit` filter to inject panels into existing blocks:

```js
var addFilter = wp.hooks.addFilter;
var InspectorControls = wp.blockEditor.InspectorControls;
var PanelBody = wp.components.PanelBody;
var TextControl = wp.components.TextControl;
var Button = wp.components.Button;
var el = wp.element.createElement;

function myControl(BlockEdit) {
  return function (props) {
    var blockName = props.name;
    // Only target specific blocks (core/image, core/cover, core/gallery)
    var targetBlocks = ['core/image', 'core/cover'];
    if (targetBlocks.indexOf(blockName) === -1) {
      return el(BlockEdit, props);
    }

    return el(
      wp.element.Fragment, null,
      el(BlockEdit, props),
      el(InspectorControls, null,
        el(PanelBody, { title: 'My Panel', initialOpen: false },
          el(TextControl, { label: 'Field', value: '', onChange: function () {} }),
          el(Button, { isPrimary: true }, 'Action')
        )
      )
    );
  };
}

addFilter('editor.BlockEdit', 'my-plugin/my-control', myControl);
```

Key points:
- `editor.BlockEdit` fires for EVERY block type — filter by `props.name`
- Use `props.attributes.id` to get attachment ID for media blocks
- InspectorControls renders in the right sidebar
- For React hooks (useState, useEffect), use `wp.element.useState()` etc.

### Adding a plugin sidebar panel

Use `registerPlugin` + `PluginSidebar` + `PluginSidebarMoreMenuItem`:

```js
var registerPlugin = wp.plugins.registerPlugin;
var PluginSidebarMoreMenuItem = wp.editPost.PluginSidebarMoreMenuItem;
var PluginSidebar = wp.editPost.PluginSidebar;
var Button = wp.components.Button;
var select = wp.data.select;
var Spinner = wp.components.Spinner;
var Notice = wp.components.Notice;

function MySidebar() {
  return el(
    wp.element.Fragment, null,
    el(PluginSidebarMoreMenuItem, { target: 'my-sidebar', icon: 'icon-name' },
      'Menu Label'
    ),
    el(PluginSidebar, { name: 'my-sidebar', title: 'Sidebar Title', icon: 'icon-name' },
      el(Button, { isPrimary: true }, 'Do Action')
    )
  );
}

registerPlugin('my-plugin-sidebar', { icon: 'icon-name', render: MySidebar });
```

Key points:
- `PluginSidebarMoreMenuItem` adds an entry under the "…" (Options) menu
- `target` must match the sidebar `name`
- Use `wp.data.select('core/editor').getCurrentPostId()` to get the current post ID
- Use `wp.apiFetch({ url: ajaxUrl, method: 'POST', body: formData })` for AJAX calls with FormData

### AJAX pattern for Gutenberg plugins

```js
var nonce = window.myPluginData.nonce;
var ajaxUrl = window.myPluginData.ajaxUrl;

function doAction() {
  var formData = new window.FormData();
  formData.append('action', 'my_ajax_action');
  formData.append('post_id', wp.data.select('core/editor').getCurrentPostId());
  formData.append('nonce', nonce);

  wp.apiFetch({ url: ajaxUrl, method: 'POST', body: formData })
    .then(function (response) {
      if (response.success) { /* handle */ }
    });
}
```

Enqueue the JS with correct WordPress script handle dependencies:
```php
add_action('enqueue_block_editor_assets', function () {
    wp_enqueue_script(
        'my-gutenberg-plugin',
        plugins_url('my-gutenberg-plugin.js', __FILE__),
        [
            'wp-plugins',
            'wp-edit-post',
            'wp-element',
            'wp-components',
            'wp-data',
            'wp-api-fetch',
            'wp-i18n',
            'wp-block-editor',
            'wp-hooks',
        ],
        filemtime(__DIR__ . '/my-gutenberg-plugin.js'),
        true
    );
    wp_localize_script('my-gutenberg-plugin', 'myPluginData', array(
        'nonce'   => wp_create_nonce('my_nonce_action'),
        'ajaxUrl' => admin_url('admin-ajax.php'),
    ));
});
```

## 📦 Block Content Parsing — Finding images by nearest heading

**⚠️ Two approaches. HTML parser preferred.**

The block-type-specific parser (`parse_blocks()`) only finds images in `core/image`, `core/gallery`, `core/cover` blocks. Images rendered by custom blocks (bm/card, custom sliders, etc.) are invisible to it. Use the HTML/DOMDocument approach instead — it renders ALL images regardless of block type.

### ✅ Preferred: HTML DOMDocument parser (catches ALL images)

```php
function find_images_with_headings($post_id) {
    $post = get_post($post_id);
    if (!$post || empty($post->post_content)) return array();

    $html = apply_filters('the_content', $post->post_content);
    if (empty($html)) return array();

    $dom = new DOMDocument();
    $libxml_errors = libxml_use_internal_errors(true);
    $dom->loadHTML('<?xml encoding="UTF-8">' . $html);
    libxml_use_internal_errors($libxml_errors);

    $xpath = new DOMXPath($dom);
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
            $class = $node->getAttribute('class');
            $attachment_id = 0;
            if (preg_match('/wp-image-(\d+)/', $class, $m)) {
                $attachment_id = (int) $m[1];
            }
            // Fallback: check parent figure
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

**Pitfalls:**
- `loadHTML()` needs `<?xml encoding="UTF-8">` prefix for UTF-8 content
- Suppress libxml errors with `libxml_use_internal_errors()` during parse
- `$node->parentNode` may not be `DOMElement` — always check `instanceof`
- Only catches images with `wp-image-NNN` class (WordPress standard)
- Custom blocks (bm/card etc.) need `data-image-id` attribute + URL->ID fallback — see `references/gutenberg-rename-plugin.md` for multi-layer attachment ID extraction

### ❌ Legacy: Block parser (only finds core/image/gallery/cover)

```php
function find_images_with_headings($post_id) {
    $post = get_post($post_id);
    if (!$post || empty($post->post_content)) return array();
    $blocks = parse_blocks($post->post_content);
    $result = array();
    walk_blocks_for_images($blocks, '', $result);
    return $result;
}
```

See `references/gutenberg-rename-plugin.md` for the full block parser + recursive walker code. This approach is kept as reference but NOT recommended for production use — it misses images from custom blocks.

### Structure of `parse_blocks()` output:
```php
// Each block has:
[
    'blockName'    => 'core/image',       // null for freeform HTML
    'attrs'        => ['id' => 123],      // block attributes
    'innerHTML'    => '<figure>...</figure>',   // serialized HTML
    'innerContent' => [...],
    'innerBlocks'  => [...],  // nested blocks (recursive)
]
```

## 🔄 Admin table drag-and-drop sorting (HTML5 DnD)

For WordPress admin list tables that need manual row reordering.

### JS — HTML5 Drag & Drop (no jQuery UI)

```js
var dragSrcRow = null;

function initDragAndDrop() {
    document.querySelectorAll('.sortable-tbody').forEach(function (tbody) {
        if (tbody.hasAttribute('data-dnd-init')) return;
        tbody.setAttribute('data-dnd-init', '1');
        tbody.querySelectorAll('tr').forEach(makeRowDraggable);
        // Auto-hook new rows added via AJAX
        new MutationObserver(function () {
            tbody.querySelectorAll('tr:not([data-draggable])').forEach(makeRowDraggable);
        }).observe(tbody, { childList: true });
    });
}

function makeRowDraggable(row) {
    if (row.hasAttribute('data-draggable')) return;
    row.setAttribute('data-draggable', '1');
    row.draggable = true;
    // Drag handle
    var handle = document.createElement('span');
    handle.className = 'drag-handle';
    handle.innerHTML = '☰';
    handle.style.cssText = 'cursor:grab;color:#999;font-size:16px;padding:4px;user-select:none;';
    var firstCell = row.querySelector('td:first-child');
    if (firstCell) firstCell.prepend(handle);
    // Events
    row.addEventListener('dragstart', function (e) {
        dragSrcRow = row; row.classList.add('dragging');
        e.dataTransfer.effectAllowed = 'move';
    });
    row.addEventListener('dragend', function () {
        document.querySelectorAll('.dragging, .dragover').forEach(function (el) {
            el.classList.remove('dragging', 'dragover');
        });
        dragSrcRow = null;
    });
}

document.addEventListener('dragover', function (e) {
    if (!dragSrcRow) return;
    var row = e.target.closest('tr[data-draggable]');
    if (!row || row === dragSrcRow) return;
    if (row.closest('tbody') !== dragSrcRow.closest('tbody')) return;
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    row.classList.add('dragover');
});

document.addEventListener('drop', function (e) {
    if (!dragSrcRow) return;
    var targetRow = e.target.closest('tr[data-draggable]');
    if (!targetRow || targetRow === dragSrcRow) return;
    if (targetRow.closest('tbody') !== dragSrcRow.closest('tbody')) return;
    e.preventDefault();
    var tbody = targetRow.closest('tbody');
    var allRows = Array.from(tbody.querySelectorAll('tr[data-draggable]'));
    var sIdx = allRows.indexOf(dragSrcRow), tIdx = allRows.indexOf(targetRow);
    if (sIdx < tIdx) targetRow.parentNode.insertBefore(dragSrcRow, targetRow.nextSibling);
    else targetRow.parentNode.insertBefore(dragSrcRow, targetRow);
    saveNewOrder(tbody);
});

function saveNewOrder(tbody) {
    var rows = tbody.querySelectorAll('tr[data-row-id]');
    var order = 0;
    var updates = [];
    rows.forEach(function (row) {
        var id = parseInt(row.getAttribute('data-row-id'), 10);
        if (!id) return;
        updates.push({ id: id, sort_order: order });
        var input = row.querySelector('input[name="sort_order"]');
        if (input) input.value = order;
        order += 10;
    });
    if (!updates.length) return;
    var fd = new FormData();
    fd.append('action', 'my_reorder_action');
    fd.append('nonce', window.myNonce);
    fd.append('updates', JSON.stringify(updates));
    fetch(window.ajaxurl, { method: 'POST', credentials: 'same-origin', body: fd })
        .then(function (r) { return r.json(); });
}
```

### PHP — AJAX reorder handler

```php
add_action('wp_ajax_my_reorder_action', 'my_reorder_handler');
function my_reorder_handler() {
    if ( ! current_user_can( 'manage_options' ) ) {
        wp_send_json_error( array( 'message' => 'No permission' ), 403 );
    }
    check_ajax_referer( 'my_reorder_action', 'nonce' );
    $updates = isset( $_POST['updates'] ) ? json_decode( wp_unslash( $_POST['updates'] ), true ) : array();
    if ( empty( $updates ) ) {
        wp_send_json_error( array( 'message' => 'No updates' ), 400 );
    }
    global $wpdb;
    $table = $wpdb->prefix . 'my_table';
    foreach ( $updates as $item ) {
        $id = (int) ( $item['id'] ?? 0 );
        $order = (int) ( $item['sort_order'] ?? 0 );
        if ( $id > 0 ) {
            $wpdb->update( $table, array( 'sort_order' => $order ), array( 'id' => $id ), array( '%d' ), array( '%d' ) );
        }
    }
    // Clear cache
    wp_cache_delete( 'my_cache_active', 'my_group' );
    wp_cache_delete( 'my_cache_all', 'my_group' );
    wp_send_json_success( array( 'updated' => count( $updates ) ) );
}
```

### CSS for drag feedback

```css
.dragging { opacity: 0.4; }
.dragover { outline: 2px dashed #2271b1; outline-offset: -2px; background: #f0f6fc; }
.drag-handle { cursor: grab; color: #999; font-size: 16px; padding: 4px; user-select: none; }
.drag-handle:active { cursor: grabbing; }
```

### PHP table row with drag handle cell

```php
// Table header — empty first column for handle:
echo '<th style="width:32px;"></th>';
// Row — data-row-id for JS to reference:
echo '<tr data-row-id="' . (int) $row->id . '">';
echo '<td class="column-drag"></td>';
// JS injects drag handle into td.column-drag
```

### ⚠️ DnD pitfalls
- MutationObserver must init BEFORE AJAX adds rows — call `initDragAndDrop()` after DOM ready
- Same-tbody constraint — always check `row.closest('tbody') !== dragSrcRow.closest('tbody')` to prevent cross-group drags
- JSON-serialize the updates array, `json_decode` in PHP — don't send individual fields
- Steps of 10 in sort_order (0, 10, 20...) leaves room for manual insertion later

## 🗂️ Backend rename handler pattern

When building AJAX handlers for attachment rename:

```php
add_action('wp_ajax_wuc_rename_attachment', array($this, 'ajax_handler'));

public function ajax_handler() {
    check_ajax_referer('my_nonce_action', 'nonce');
    if (!current_user_can('upload_files')) {
        wp_send_json_error(array('message' => 'No permission'));
    }
    $id = (int) ($_POST['attachment_id'] ?? 0);
    $title = sanitize_text_field(wp_unslash($_POST['new_title'] ?? ''));
    $post_id = (int) ($_POST['post_id'] ?? 0);
    if (!$id || !$title) {
        wp_send_json_error(array('message' => 'Missing params'));
    }

    // 0. Record old URL before rename (for updating custom block attrs)
    $old_url = wp_get_attachment_url($id);

    // 1. Rename file (includes hash token: slug-a1b2c3d4.jpg)
    rename_attachment_to_title($id, $title, false);

    // 2. Update post_title and alt
    $clean = trim(wp_strip_all_tags($title));
    wp_update_post(array('ID' => $id, 'post_title' => $clean));
    update_post_meta($id, '_wp_attachment_image_alt', $clean);

    // 3. Update custom block imageUrl attrs in the current post
    $new_url = wp_get_attachment_url($id);
    if ($post_id > 0 && $old_url !== $new_url) {
        update_card_block_urls($post_id, array($old_url => $new_url));
    }

    // 4. Return new info
    wp_send_json_success(array(
        'title' => $clean,
        'file'  => basename(get_attached_file($id)),
        'url'   => $new_url,
    ));
}
```

### ⚠️ CRITICAL: Update custom block attributes after rename

After renaming an attachment file, **custom blocks that reference the old URL will show broken images**. WordPress core blocks (`core/image`) use `update_attached_file()` + metadata which auto-resolves via `wp_get_attachment_url()`. Custom blocks (like `bm/card`) store `imageUrl` as a hardcoded attribute string in serialized block content — it does NOT auto-update.

**Pattern: collect old→new URL map → parse blocks → update attrs → serialize back**

```php
function update_card_block_urls($post_id, $url_map) {
    if (empty($url_map)) return 0;
    $post = get_post($post_id);
    if (!$post || empty($post->post_content)) return 0;

    $blocks = parse_blocks($post->post_content);
    $updated = _walk_card_blocks($blocks, $url_map);
    if ($updated > 0) {
        wp_update_post(array(
            "ID" => $post_id,
            "post_content" => wp_slash(serialize_blocks($blocks)),
        ));
    }
    return $updated;
}

function _walk_card_blocks(&$blocks, $url_map) {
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
            $count += _walk_card_blocks($block["innerBlocks"], $url_map);
        }
    }
    unset($block);
    return $count;
}
```

**Key details:**
- Call BEFORE `wp_send_json_success()` — the AJAX response comes after
- Use `serialize_blocks()` to convert block tree back to serialized format
- Use `wp_slash()` because `wp_update_post()` expects slashed data for `post_content`
- The `&$blocks` reference is critical for recursive modification

### 🔐 Hash token in filename

Always append a unique hash to prevent filename collisions:

```php
// In rename_attachment_to_title():
$hash = '';
if ($file && file_exists($file)) {
    $hash = @md5_file($file);
}
$token = $this->build_unique_name_token($hash);  // first 8 hex chars of MD5
$target_basename = wp_unique_filename($directory, $slug . '-' . $token . '.' . $extension);
```

Result: `staircase-a1b2c3d4.jpg` (same slug, different content → different hash → no collision).

## Deploy flow
1. Develop in `src/block-name/` and `blocks/block-name/`
2. Run `node build-scripts.js` to compile SCSS and copy JS
3. `tar czf - . | ssh host "tar xzf - -C /docker/volume/path/your-plugin"`
4. Fix permissions (pitfall #3)
5. Test via wp-cli or curl

### Reference files
- `references/block-designs-three-blocks.md` — Block design patterns (Card, Slider, Tooltip) from the initial development session
- `references/splide-integration-debug.md` — Splide v4.1.4 integration issues and fixes: double-parse bug, class requirement, full working render.php + slider-init.js patterns
- `references/gutenberg-rename-plugin.md` — Gutenberg rename plugin: inline rename inspector panel + mass rename by headings sidebar + complete AJAX PHP handlers
