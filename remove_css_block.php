<?php
$css_file = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($css_file);

// The block to remove
$block = <<<'CSS'
/* ---------- Desktop: stretch children to equal height ---------- */
@media (min-width: 782px) {
    .gbm-scroll.swiper,
    .gbm-scroll-sm.swiper {
        display: grid;
        grid-auto-flow: column;
        grid-auto-columns: 1fr;
        gap: var(--wp--style--block-gap, 1rem);
        align-items: stretch;
    }
    .gbm-scroll.swiper .wp-block-cover {
        min-height: 100%;
    }
    .gbm-scroll-sm.swiper .wp-block-cover {
        min-height: 100%;
    }
}
CSS;

$new_css = str_replace($block, '', $css);
file_put_contents($css_file, $new_css);

echo "Old CSS length: " . strlen($css) . "\n";
echo "New CSS length: " . strlen($new_css) . "\n";
echo "Block removed: " . (strpos($css, $block) !== false ? "YES (before)" : "NO") . "\n";
echo "Block still present: " . (strpos($new_css, $block) !== false ? "YES" : "NO") . "\n";
