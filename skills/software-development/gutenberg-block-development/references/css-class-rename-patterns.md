# CSS Class Rename Patterns (pg- → gbm-, legacy slider → gbm-slider-*)

When renaming CSS class prefixes across a WordPress theme + plugin stack, you MUST update FOUR layers:

## Layer 1: CSS files

Use `sed` with the dot-prefixed pattern to catch class selectors but NOT property values:

```bash
# ✅ Catch CSS class selectors (.pg-reviews → .gbm-reviews)
docker exec wp-demo sed -i 's/\.pg-/.gbm-/g' path/to/file.css

# CSS custom properties need separate handling:
docker exec wp-demo sed -i 's/--pg-rev-/--gbm-rev-/g' path/to/file.css

# CSS counter names:
docker exec wp-demo sed -i 's/pg-steps-list/gbm-steps-list/g' path/to/file.css
```

## Layer 2: JavaScript files

Replace both string literals AND selector strings:

- Class checks: `.contains('pg-reviews')` → `.contains('gbm-reviews')`
- Selector strings: `'.pg-reviews .pg-rev-text'` → `'.gbm-reviews .gbm-rev-text'`
- Template literals with HTML: `<div class="pg-details-modal__backdrop">` → `<div class="gbm-details-modal__backdrop">`
- Data attributes: `data-pg-details-close` → `data-gbm-details-close`
- DOM property: `el.classList.contains('slider-all')` → `el.classList.contains('gbm-slider')`

**Important:** Do NOT blindly replace all `pg-` — some are in `swiper-pagination`, `swiper-button-prev/next` etc.

## Layer 3: Database content (post_content, postmeta)

Write a PHP script that does `str_replace()` per class:

```php
$replacements = [
    'pg-reviews' => 'gbm-reviews',
    'pg-rev-tag' => 'gbm-rev-tag',
    'pg-rev-text' => 'gbm-rev-text',
    'pg-rev-footer' => 'gbm-rev-footer',
    'pg-rev-meta' => 'gbm-rev-meta',
    'pg-steps' => 'gbm-steps',
    'pg-trust' => 'gbm-trust',
    'pg-services' => 'gbm-services',
    'pg-steps-list' => 'gbm-steps-list',
    'pg-review-card' => 'gbm-review-card',
    'pg-rev-more' => 'gbm-rev-more',
    'pg-reviews-nav' => 'gbm-reviews-nav',
    'pg-details-help' => 'gbm-details-help',
    'pg-details-content' => 'gbm-details-content',
    'pg-details-modal' => 'gbm-details-modal',
    // Old slider classes
    'slider-all' => 'gbm-slider',
    'slider-mobile' => 'gbm-slider-mob',
    'slider-pc-2' => 'gbm-slider-2',
    'slider-pc-3' => 'gbm-slider-3',
    'scroll-row' => 'gbm-scroll',
    'scroll-row-mini' => 'gbm-scroll-sm',
    'slider-mini' => 'gbm-scroll-sm',
    'mobile-stack-2' => 'gbm-grid-2-mob',
    'mobile-hide' => 'gbm-hide-mob',
    'quote-accent' => 'gbm-quote-accent',
];
```

Execute via wp-cli:
```bash
docker exec wp-demo wp --allow-root eval-file /tmp/update-script.php
```

## Layer 4: Plugin defaults and migration

In `gblocks-block-modes.php`:

1. **Update `gbm_get_default_modes()`** — use only `gbm-*` class names, remove old names
2. **Update `gbm_migrate_legacy_mode_names()`** — handle ALL old→new mappings in one loop:

```php
function gbm_migrate_legacy_mode_names() {
    global $wpdb;
    $table_name = gbm_get_table_name();
    
    $legacy_map = array(
        'slider-mini'     => array( 'gbm-scroll-sm', 'Горизонтальный скролл мини' ),
        'mobile-stack-2'  => array( 'gbm-grid-2-mob', '2 в ряд' ),
        'slider-mobile'   => array( 'gbm-slider-mob', 'Слайдер только на мобильном' ),
        'slider-all'      => array( 'gbm-slider', 'Слайдер всегда' ),
        'mobile-hide'     => array( 'gbm-hide-mob', 'Скрыть на мобильных' ),
        'scroll-row'      => array( 'gbm-scroll', 'Горизонтальный скролл' ),
        'scroll-row-mini' => array( 'gbm-scroll-sm', 'Горизонтальный скролл мини' ),
        'slider-pc-2'     => array( 'gbm-slider-2', 'Слайдер десктоп 2 слайда' ),
        'slider-pc-3'     => array( 'gbm-slider-3', 'Слайдер десктоп 3 слайда' ),
        'quote-accent'    => array( 'gbm-quote-accent', 'Цитата с акцентом' ),
    );

    foreach ( $legacy_map as $old_class => $new ) {
        $wpdb->update( $table_name,
            array( 'option_class' => $new[0], 'option_label' => $new[1] ),
            array( 'option_class' => $old_class ),
            array( '%s', '%s' ), array( '%s' )
        );
    }
}
```

## Pitfalls

- **CSS custom properties** (`--pg-rev-*`) are NOT caught by `sed 's/\.pg-/.gbm-/g'` — need separate `sed 's/--pg-rev-/--gbm-rev-/g'`
- **CSS counter names** (`counter-reset: pg-steps-list`) are NOT caught either
- **JS string interpolation** with template literals needs exact match on the attribute value
- **Swiper built-in classes** (.swiper-pagination, swiper-button-prev/next) must NOT be renamed
- **Old slider class names** in the JS (`slider-all`, `slider-pc-2`) must be updated simultaneously with the DB content — otherwise the slider JS looks for classes that content no longer has
- **Verify completeness** after all changes: `grep -rn "pg-"` should only match things like `swiper-pagination`, `swiper-button-prev`
- **CSS specificity trap after rename**: New `.gbm-grid-2-mob` rules often have lower specificity than competing `#primary .entry-content .is-layout-grid` (1-column mobile default). Use the same ID prefix: `#primary .entry-content .is-layout-grid.gbm-grid-2-mob { ... }`. Also handle `landing-grid-scroll` variant.
- **JS property names break with hyphens**: Renaming `gblocks` → `gbm-template` in JS creates syntax errors: `el.gbm-templateNavContainer` won't parse. Use camelCase: `el.gbmTemplateNavContainer`. Same applies to dataset: `el.dataset.gbmTemplateSwiperPrepared` not `el.dataset.gbm-templateSwiperPrepared`. Run `node --check file.js` after rename.
