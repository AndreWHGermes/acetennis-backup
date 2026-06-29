<?php
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($path);

// Remove the previous equal-height block if present
$start = strpos($css, '/* ---------- ОДИНАКОВАЯ ВЫСОТА КАРТОЧЕК В СЛАЙДЕРАХ ---------- */');
if ($start !== false) {
    $next = strpos($css, '/* ', $start + 5);
    if ($next === false) {
        $css = substr($css, 0, $start);
    } else {
        $css = substr($css, 0, $start) . substr($css, $next);
    }
    $css = rtrim($css);
}

// Replace the old desktop block
$old = '/* ---------- Desktop: stretch children to equal height ---------- */';
$new = '/* ---------- Desktop: равная высота карточек (grid) ---------- */
@media (min-width: 782px) {
    .gbm-scroll,
    .gbm-scroll-sm {
        display: grid !important;
        grid-auto-flow: column !important;
        grid-auto-columns: 1fr !important;
        align-items: stretch !important;
        gap: var(--wp--style--block-gap, 1rem) !important;
    }
    .gbm-scroll > *,
    .gbm-scroll-sm > * {
        height: 100% !important;
        min-height: 100% !important;
    }
    .gbm-scroll .wp-block-cover,
    .gbm-scroll-sm .wp-block-cover {
        min-height: 100% !important;
    }
}
';
$pos = strpos($css, $old);
if ($pos !== false) {
    // Find end of old block
    $end = strpos($css, '}', $pos);
    if ($end !== false) {
        // Find next comment after }
        $nextLine = strpos($css, "\n", $end) + 1;
        $before = substr($css, 0, $pos);
        $after = substr($css, $nextLine);
        $css = $before . $new . $after;
    }
}

$new_rules = <<<CSS

/* ---------- РАВНАЯ ВЫСОТА КАРТОЧЕК В СЛАЙДЕРАХ ---------- */

/* Cover блоки внутри слайдов */
.gbm-slider .wp-block-cover,
.gbm-slider-2 .wp-block-cover,
.gbm-slider-3 .wp-block-cover,
.gbm-slider-mob .wp-block-cover {
    min-height: 100% !important;
}

/* bm-card-stack внутри всех слайдеров */
.gbm-slider .bm-card-stack,
.gbm-slider-2 .bm-card-stack,
.gbm-slider-3 .bm-card-stack,
.gbm-slider-mob .bm-card-stack {
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
}

/* Каждый слайд — flex-контейнер */
.gbm-slider .swiper-slide,
.gbm-slider-2 .swiper-slide,
.gbm-slider-3 .swiper-slide,
.gbm-slider-mob .swiper-slide {
    display: flex !important;
    flex-direction: column !important;
    height: auto !important;
}

/* Внутренность слайда — растянуть */
.gbm-slider .swiper-slide > *,
.gbm-slider-2 .swiper-slide > *,
.gbm-slider-3 .swiper-slide > *,
.gbm-slider-mob .swiper-slide > * {
    flex: 1 1 auto !important;
    height: 100% !important;
}
CSS;

if (strpos($css, 'РАВНАЯ ВЫСОТА КАРТОЧЕК В СЛАЙДЕРАХ') === false) {
    $css = rtrim($css) . "\n" . $new_rules;
}

file_put_contents($path, $css);
echo "CSS UPDATED OK\n";
printf("New CSS size: %d bytes\n", strlen($css));
