<?php
$css = file_get_contents("/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css");

$old = '@media (min-width: 782px) {
    .gbm-slider-mob {
        display: grid !important;
        grid-template-columns: repeat(3, 1fr) !important;
        gap: var(--wp--style--block-gap, 1rem) !important;
    }
    /* Remove swiper classes on desktop so they don\'t interfere */
    .gbm-slider-mob .swiper-wrapper {
        display: contents !important;
    }
    .gbm-slider-mob .swiper-slide {';

$new = '@media (min-width: 782px) {
    .gbm-slider-mob.swiper {
        display: grid !important;
        grid-template-columns: repeat(3, 1fr) !important;
        gap: var(--wp--style--block-gap, 1rem) !important;
    }
    /* Desktop: override swiper wrapper */
    .gbm-slider-mob.swiper .swiper-wrapper {
        display: contents !important;
    }
    .gbm-slider-mob.swiper .swiper-slide {';

$css = str_replace($old, $new, $css);
file_put_contents("/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css", $css);
echo "CSS_FIXED:" . (strpos($css, '.gbm-slider-mob.swiper {') !== false ? "YES" : "FAIL") . "\n";
