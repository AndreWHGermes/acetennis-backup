<?php
$file = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = <<<'CSS'

/* ---------- МОБИЛЬНЫЙ: Swiper — одинаковая высота слайдов ---------- */
@media (max-width: 781px) {
    /* Все слайды в Swiper — одинаковой высоты */
    .gbm-slider.swiper .swiper-wrapper,
    .gbm-slider-2.swiper .swiper-wrapper,
    .gbm-slider-3.swiper .swiper-wrapper,
    .gbm-slider-mob.swiper .swiper-wrapper {
        align-items: stretch !important;
    }

    .gbm-slider.swiper .swiper-slide,
    .gbm-slider-2.swiper .swiper-slide,
    .gbm-slider-3.swiper .swiper-slide,
    .gbm-slider-mob.swiper .swiper-slide {
        display: flex !important;
        flex-direction: column !important;
        height: auto !important;
    }

    .gbm-slider.swiper .swiper-slide > *,
    .gbm-slider-2.swiper .swiper-slide > *,
    .gbm-slider-3.swiper .swiper-slide > *,
    .gbm-slider-mob.swiper .swiper-slide > *,
    .gbm-scroll.swiper .swiper-slide > *,
    .gbm-scroll-sm.swiper .swiper-slide > * {
        flex: 1 1 auto !important;
        height: 100% !important;
        min-height: 100% !important;
    }

    /* Cover блоки внутри слайдов на мобильном */
    .gbm-slider .wp-block-cover,
    .gbm-slider-2 .wp-block-cover,
    .gbm-slider-3 .wp-block-cover,
    .gbm-slider-mob .wp-block-cover {
        min-height: 100% !important;
        height: 100% !important;
    }

    /* bm-card-stack в мобильном слайдере */
    .gbm-slider .bm-card-stack,
    .gbm-slider-2 .bm-card-stack,
    .gbm-slider-3 .bm-card-stack,
    .gbm-slider-mob .bm-card-stack {
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
    }

    /* Для gbm-scroll и gbm-scroll-sm на мобильном */
    .gbm-scroll > * > *,
    .gbm-scroll-sm > * > * {
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
    }
    .gbm-scroll .wp-block-cover,
    .gbm-scroll-sm .wp-block-cover {
        min-height: 100% !important;
        height: 100% !important;
    }
}
CSS;

$content = file_get_contents($file);
if ($content === false) {
    echo "ERROR: Cannot read $file\n";
    exit(1);
}
file_put_contents($file, $content, FILE_APPEND);
if (file_put_contents($file, $css, FILE_APPEND) !== false) {
    echo "OK: CSS appended successfully\n";
    echo "Total lines: " . count(file($file)) . "\n";
} else {
    echo "ERROR: Failed to write CSS\n";
    exit(1);
}
