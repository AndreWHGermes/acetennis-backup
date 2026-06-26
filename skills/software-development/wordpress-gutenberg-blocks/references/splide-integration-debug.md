# Splide.js v4.1.4 Integration — Debug Record

## Two bugs encountered

### Bug 1: `[splide] Invalid JSON` — double-parse on `data-splide-options`

**Cause:** Splide v4 constructor internally calls `el.getAttribute('data-splide-options')` and `JSON.parse()` on it — in ADDITION to your own init script doing the same. If entities or any edge case makes the browser return a slightly different string, Splide's internal parse throws even though yours succeeds.

**Fix:** Never use `data-splide-options`. Use a custom attribute name like `data-bm-slider`.

### Bug 2: `[splide] A track/list element is missing` — root needs class `splide`

**Cause:** Splide v4's Elements component calls `query(this.root, '.splide__track')` and finds nothing — despite `el.querySelector('.splide__track')` working fine from devtools. Splide v4.1.4 requires the root carousel element to have `class="splide"` for Elements.setup() to function.

**Fix:** Add the `splide` class to the root:
```php
$wrapper_attr = get_block_wrapper_attributes(['class' => 'splide']);
```

## Full working render.php pattern

```php
<?php
$wrapper_attr = get_block_wrapper_attributes(['class' => 'splide']);  // ← CRITICAL

$slides_desktop = (int)($attributes['slidesDesktop'] ?? 3);
$slides_tablet  = (int)($attributes['slidesTablet'] ?? 2);
$slides_mobile  = (int)($attributes['slidesMobile'] ?? 1);
$gap            = (int)($attributes['gap'] ?? 16);
$autoplay       = !empty($attributes['autoplay']);
$autoplay_speed = (int)($attributes['autoplaySpeed'] ?? 3000);
$arrows         = !empty($attributes['arrows']);
$dots           = !empty($attributes['dots']);
$loop           = !empty($attributes['loop']);
$height         = $attributes['height'] ?? '';

$splide_json = htmlspecialchars(json_encode([
    'perPage'     => $slides_desktop,
    'perMove'     => 1,
    'gap'         => $gap . 'px',
    'autoplay'    => $autoplay,
    'interval'    => $autoplay_speed,
    'arrows'      => $arrows,
    'pagination'  => $dots,
    'type'        => $loop ? 'loop' : 'slide',
    'breakpoints' => [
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
        <div class="splide__list">
            <?php echo $content; ?>
        </div>
    </div>
</div>
```

## Full working slider-init.js pattern

```js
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

## Deploy checklist

After `scp`-ing plugin files into the container:
```bash
docker exec wp-demo chown www-data:www-data /var/www/html/wp-content/plugins/bm-blocks/blocks/slider/render.php
docker exec wp-demo chmod 644 /var/www/html/wp-content/plugins/bm-blocks/blocks/slider/render.php
docker exec wp-demo chown www-data:www-data /var/www/html/wp-content/plugins/bm-blocks/blocks/slider/slider-init.js
docker exec wp-demo chmod 644 /var/www/html/wp-content/plugins/bm-blocks/blocks/slider/slider-init.js
```

Files deployed via `scp` get uid from the source container (e.g. `hermes:hermes` = 10000:10000) and Apache's `www-data` can't read them → PHP silently fails with 500.
