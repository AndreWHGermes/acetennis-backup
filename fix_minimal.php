<?php
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($path);

// Fix 1: Remove ::after for gbm-slider-mob (extra 4th slide on mobile)
$old = ".gbm-slider.swiper .swiper-wrapper::after,
    .gbm-slider-2.swiper .swiper-wrapper::after,
    .gbm-slider-3.swiper .swiper-wrapper::after,
    .gbm-slider-mob.swiper .swiper-wrapper::after {";
$new = ".gbm-slider.swiper .swiper-wrapper::after,
    .gbm-slider-2.swiper .swiper-wrapper::after,
    .gbm-slider-3.swiper .swiper-wrapper::after {";
$css = str_replace($old, $new, $css);

// Fix 2: Add stretch for gbm-scroll on mobile (no fixed values, just structure)
$add = "\n
/* Равная высота скролла на мобильном — только структура */
@media (max-width: 781px) {
    .gbm-scroll,
    .gbm-scroll-sm {
        align-items: stretch;
    }
}
";
$css .= $add;

file_put_contents($path, $css);
echo "OK " . strlen($css) . " bytes\n";
echo "Deleted mob after: " . (strpos($css, 'gbm-slider-mob.swiper .swiper-wrapper::after') === false ? 'YES' : 'NO') . "\n";
