# Splide v4.1.4 Integration with BM Blocks

## The Two Bugs

### Bug 1: `[splide] Invalid JSON` — Splide reads `data-splide-options` internally

Splide's constructor calls `JSON.parse(el.getAttribute('data-splide-options'))` and throws if it fails. This happens even if you already pass parsed options as the second argument.

Root cause: `htmlspecialchars(json_encode($data), ENT_QUOTES)` encodes `"` as `&quot;`. When the attribute is `data-splide-options='{&quot;key&quot;:1}'`, Splide's internal parse may fail depending on the browser's entity decoding (works in modern browsers but Splide's internal assertion may still reject it).

**Fix:** Rename the attribute to something Splide doesn't read:
```php
// render.php — change from:
data-splide-options='<?php echo $splide_json; ?>'
// to:
data-bm-slider='<?php echo $splide_json; ?>'
```

```javascript
// slider-init.js — change from:
var optionsStr = el.getAttribute('data-splide-options');
// to:
var optionsStr = el.getAttribute('data-bm-slider');
```

### Bug 2: `"A track/list element is missing"` — Splide requires `splide` class on root

Splide's Elements component does `query(this.root, '.splide__track')` during `mount()`. On a WordPress block wrapper (class `wp-block-bm-slider`), this returns `null` — even though `splide__track` IS present as a child. Adding the `splide` class fixes it.

**Fix:**
```php
$wrapper_attr = get_block_wrapper_attributes([
    'class' => 'splide'
]);
```

## Working slider-init.js

```javascript
document.addEventListener('DOMContentLoaded', function () {
    var sliders = document.querySelectorAll('[data-bm-slider]');
    sliders.forEach(function (el) {
        try {
            var optionsStr = el.getAttribute('data-bm-slider');
            if (!optionsStr) return;
            var options = JSON.parse(optionsStr);
            if (typeof Splide !== 'undefined') {
                new Splide(el, options).mount();
            }
        } catch (e) {
            console.warn('BM Slider: invalid options', e);
        }
    });
});
```

## render.php structure (working)

```php
<?php
$wrapper_attr = get_block_wrapper_attributes(['class' => 'splide']);
// ... build $splide_json ...
?>
<div <?php echo $wrapper_attr; ?>
    data-bm-slider='<?php echo $splide_json; ?>'
    <?php echo $height ? 'style="min-height:' . esc_attr($height) . '"' : ''; ?>
>
    <div class="splide__track">
        <div class="splide__list">
            <?php echo $content; ?>
        </div>
    </div>
</div>
```

## CDN URLs (Splide v4.1.4)

```
CSS: https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.4/dist/css/splide.min.css
JS:  https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.4/dist/js/splide.min.js
```

## Diagnosis Flow

1. Open page in browser
2. Check console for `[splide]` errors
3. If `Invalid JSON` → rename attribute from `data-splide-options` to custom name
4. If `A track/list element is missing` → add `splide` class to root element
5. Verify `el.querySelector('.splide__track')` works in browser console
6. Verify Splide arrows/dots appear in the DOM after mount
