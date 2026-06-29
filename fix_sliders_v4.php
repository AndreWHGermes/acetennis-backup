<?php
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($path);

$old = "/* ---------- Desktop: stretch children to equal height ---------- */
@media (min-width: 782px) {
    .gbm-scroll.swiper,
    .gbm-scroll-sm.swiper {
        display: grid;
        grid-auto-flow: column;
        grid-auto-columns: 1fr;
        gap: var(--wp--style--block-gap, 1rem);
    }
}";

$new = "/* ---------- Desktop: stretch children to equal height ---------- */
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
}";

$result = str_replace($old, $new, $css);
if ($result === $css) {
    echo "REPLACE_FAILED\n";
    exit(1);
}
file_put_contents($path, $result);
echo "OK " . strlen($result) . " bytes\n";
