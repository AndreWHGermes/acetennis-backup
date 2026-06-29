<?php
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($path);

$rules_block = <<<CSS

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

// Remove existing equal-height block if present
$start_marker = '/* ---------- ОДИНАКОВАЯ ВЫСОТА КАРТОЧЕК В СЛАЙДЕРАХ ---------- */';
$start_pos = strpos($css, $start_marker);
if ($start_pos !== false) {
    // Find the end (next block comment or end of file)
    $next_block = strpos($css, '/* ', $start_pos + 5);
    if ($next_block !== false && $next_block > $start_pos) {
        $css = substr($css, 0, $start_pos) . substr($css, $next_block);
    } else {
        $css = substr($css, 0, $start_pos);
    }
    $css = rtrim($css);
}

// Also fix - replace the desktop align-items section for gbm-scroll
$old_desktop_block = '/* ---------- Desktop: stretch children to equal height ---------- */';
$new_desktop_block = '/* ---------- Desktop: stretch children to equal height ---------- */' . "
" . 
'@media (min-width: 782px) {' . "
" .
'    .gbm-scroll,' . "
" .
'    .gbm-scroll-sm {' . "
" .
'        display: flex !important;' . "
" .
'        flex-wrap: nowrap !important;' . "
" .
'        align-items: stretch !important;' . "
" .
'        gap: 1rem;' . "
" .
'    }' . "
" .
'    .gbm-scroll > *,' . "
" .
'    .gbm-scroll-sm > * {' . "
" .
'        flex: 1;' . "
" .
'        height: 100% !important;' . "
" .
'    }' . "
" .
'}';

// Find the old desktop block and replace it
$old_desktop_pos = strpos($css, '/* ---------- Desktop: stretch children to equal height ---------- */');
if ($old_desktop_pos !== false) {
    // Find the end of this section (next comment or end brace)
    $section_end = strpos($css, '/* ', $old_desktop_pos + 5);
    if ($section_end === false || $section_end > $old_desktop_pos + 500) {
        $section_end = strpos($css, '}', $old_desktop_pos + 5);
        if ($section_end !== false) $section_end = strpos($css, "
", $section_end) + 1;
    }
    if ($section_end !== false && $section_end > $old_desktop_pos) {
        $before = substr($css, 0, $old_desktop_pos);
        $after = substr($css, $section_end);
        $css = $before . $new_desktop_block . "
" . $after;
    }
}

// Append rules if not already present
if (strpos($css, 'ОДИНАКОВАЯ ВЫСОТА КАРТОЧЕК') === false) {
    $css = rtrim($css) . "
" . $rules_block;
}

file_put_contents($path, $css);
echo "CSS UPDATED OK
";
echo "New CSS size: " . strlen($css) . " bytes
";
