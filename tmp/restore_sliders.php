<?php
require_once '/var/www/html/wp-load.php';

$post = get_post(111);
$content = $post->post_content;

// Find position before "10. Горизонтальный скролл"
$insert_pos = strpos($content, '10. Горизонтальный скролл');
if ($insert_pos === false) { echo "NOT_FOUND_SECTION_10\n"; exit; }

// Build slider 7 content (3 cards)
$slider7_cards = '';
$cards7 = [
    ['title' => 'Modern Loft', 'desc' => 'Светлый лофт с панорамными окнами. Металл, дерево, бетон.'],
    ['title' => 'Scandinavian', 'desc' => 'Скандинавский минимализм. Белый дуб, натуральный камень.'],
    ['title' => 'Art Deco', 'desc' => 'Ар-деко с латунью и мрамором. Роскошь и геометрия.'],
];
foreach ($cards7 as $c) {
    $slider7_cards .= <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack"><!-- wp:image {"id":90,"sizeSlug":"medium_large","linkDestination":"none"} -->
<figure class="wp-block-image size-medium_large"><img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt="" class="wp-image-90"/></figure>
<!-- /wp:image -->
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">{$c['title']}</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>{$c['desc']}</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

CARD;
}

$slider7 = <<<BLOCK
<!-- wp:heading -->
<h2 class="wp-block-heading">7. Слайдер gbm-slider — по 1 карточке</h2>
<!-- /wp:heading -->

<!-- wp:group {"className":"gbm-slider swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider swiper">
$slider7_cards</div>
<!-- /wp:group -->

<!-- wp:separator -->
<hr class="wp-block-separator has-alpha-channel-opacity"/>
<!-- /wp:separator -->

BLOCK;

// Build slider 8 content (5 cards)
$slider8_cards = '';
$cards8 = [
    ['title' => 'Проект A', 'desc' => 'Дуб, ковка, стекло. Классика.'],  
    ['title' => 'Проект B', 'desc' => 'Ясень, нержавейка, LED. Модерн.'],
    ['title' => 'Проект C', 'desc' => 'Бук, перила с балясинами.'],
    ['title' => 'Проект D', 'desc' => 'Металл, ковка, винтовая.'],
    ['title' => 'Проект E', 'desc' => 'Стекло, подсветка, хайтек.'],
];
foreach ($cards8 as $c) {
    $slider8_cards .= <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack"><!-- wp:image {"id":90,"sizeSlug":"medium_large","linkDestination":"none"} -->
<figure class="wp-block-image size-medium_large"><img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt="" class="wp-image-90"/></figure>
<!-- /wp:image -->
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">{$c['title']}</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>{$c['desc']}</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

CARD;
}

$slider8 = <<<BLOCK
<!-- wp:heading -->
<h2 class="wp-block-heading">8. Слайдер gbm-slider-2 — по 2 карточки</h2>
<!-- /wp:heading -->

<!-- wp:group {"className":"gbm-slider-2 swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-2 swiper">
$slider8_cards</div>
<!-- /wp:group -->

<!-- wp:separator -->
<hr class="wp-block-separator has-alpha-channel-opacity"/>
<!-- /wp:separator -->

BLOCK;

// Build slider 9 content (5 cards)
$slider9_cards = '';
$cards9 = [
    ['title' => 'Премиум A', 'desc' => 'Дуб, ковка, витраж.'],
    ['title' => 'Премиум B', 'desc' => 'Мрамор, латунь, LED.'],
    ['title' => 'Премиум C', 'desc' => 'Красное дерево, бронза.'],
    ['title' => 'Премиум D', 'desc' => 'Оникс, подсветка, стекло.'],
    ['title' => 'Премиум E', 'desc' => 'Массив дуба, художественная ковка.'],
];
foreach ($cards9 as $c) {
    $slider9_cards .= <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack"><!-- wp:image {"id":90,"sizeSlug":"medium_large","linkDestination":"none"} -->
<figure class="wp-block-image size-medium_large"><img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt="" class="wp-image-90"/></figure>
<!-- /wp:image -->
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">{$c['title']}</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>{$c['desc']}</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

CARD;
}

$slider9 = <<<BLOCK
<!-- wp:heading -->
<h2 class="wp-block-heading">9. Слайдер gbm-slider-3 — по 3 карточки</h2>
<!-- /wp:heading -->

<!-- wp:group {"className":"gbm-slider-3 swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-3 swiper">
$slider9_cards</div>
<!-- /wp:group -->

<!-- wp:separator -->
<hr class="wp-block-separator has-alpha-channel-opacity"/>
<!-- /wp:separator -->

BLOCK;

// Insert before section 10
$newContent = substr_replace($content, $slider7 . $slider8 . $slider9, $insert_pos, 0);

$updated = wp_update_post(['ID' => 111, 'post_content' => $newContent]);
echo "Updated: " . ($updated ? 'YES' : 'NO') . "\n";
echo "Content size: " . strlen($newContent) . "\n";
echo "Has sliders: " . (strpos($newContent, 'gbm-slider') !== false ? 'YES' : 'NO') . "\n";
