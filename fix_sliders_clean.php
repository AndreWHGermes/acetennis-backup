<?php
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($path);

$old_block = "/* ---------- Desktop: stretch children to equal height ---------- */
@media (min-width: 782px) {
    .gbm-scroll,
    .gbm-scroll-sm {
        align-items: stretch !important;
    }

    /* Section 6: gbm-slider-mob in CSS Grid mode - children already stretch via grid */
}";

$new_block = "/* ---------- Desktop: stretch children to equal height (grid) ---------- */
@media (min-width: 782px) {
    .gbm-scroll.swiper,
    .gbm-scroll-sm.swiper {
        display: grid !important;
        grid-auto-flow: column;
        grid-auto-columns: 1fr;
        gap: var(--wp--style--block-gap, 1rem);
    }
}";

$new_css = str_replace($old_block, $new_block, $css);

if ($new_css === $css) {
    echo "BLOCK NOT FOUND - trying alternative\n";
    // Append instead
    $new_css = $css . "\n\n" . $new_block . "\n";
}

file_put_contents($path, $new_css);
echo "OK\nSize: " . strlen($new_css) . " bytes\n";
