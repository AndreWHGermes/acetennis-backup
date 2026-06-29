<?php
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($path);

$new_rules = <<<CSS

/* ---------- ОДИНАКОВАЯ ВЫСОТА КАРТОЧЕК В СЛАЙДЕРАХ ---------- */

/* Cover блоки внутри слайдов — растягиваем на всю высоту */
.gbm-slider.swiper .wp-block-cover,
.gbm-slider-2.swiper .wp-block-cover,
.gbm-slider-3.swiper .wp-block-cover,
.gbm-slider-mob.swiper .wp-block-cover,
.gbm-scroll.swiper .wp-block-cover,
.gbm-scroll-sm.swiper .wp-block-cover {
    height: 100% !important;
    min-height: 100% !important;
}

/* bm-card-stack внутри слайдов — добиваем растяжение */
.gbm-slider.swiper .bm-card-stack,
.gbm-slider-2.swiper .bm-card-stack,
.gbm-slider-3.swiper .bm-card-stack,
.gbm-slider-mob.swiper .bm-card-stack,
.gbm-scroll.swiper .bm-card-stack,
.gbm-scroll-sm.swiper .bm-card-stack {
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
}

/* Слайд внутри flex-контейнера — сам растягивается */
.gbm-scroll.swiper .swiper-slide,
.gbm-scroll-sm.swiper .swiper-slide {
    display: flex !important;
    flex-direction: column !important;
    height: auto !important;
}

/* Внутреннее содержимое слайда — fill */
.gbm-scroll.swiper .swiper-slide > *,
.gbm-scroll-sm.swiper .swiper-slide > * {
    flex: 1 1 auto !important;
    height: 100% !important;
}
CSS;

if (strpos($css, 'ОДИНАКОВАЯ ВЫСОТА КАРТОЧЕК') === false) {
    $css = rtrim($css) . "\n" . $new_rules;
    file_put_contents($path, $css);
    echo "CSS UPDATED OK\n";
    echo "New CSS size: " . strlen($css) . " bytes\n";
} else {
    echo "CSS ALREADY HAS THESE RULES\n";
}
