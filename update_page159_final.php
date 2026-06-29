<?php
require_once '/var/www/html/wp-load.php';

$post_id = 159;
$post = get_post($post_id);
$content = $post->post_content;

$new_sections = '
<!-- wp:spacer {"height":"40px"} -->
<div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">3. gbm-slider — без Cover</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Swiper, 1 слайд на десктопе, пагинация + стрелки. Частичный показ 75% на мобильном.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-slider","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 1</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Первая карточка</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 2</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Вторая карточка</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 3</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Третья карточка</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:spacer {"height":"40px"} -->
<div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">4. gbm-slider-2 — без Cover</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Swiper, 2 слайда на десктопе, 1 на мобильном. Пагинация + стрелки.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-slider-2","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-2">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка A</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание A</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка B</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание B</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка C</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание C</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка D</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание D</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:spacer {"height":"40px"} -->
<div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">5. gbm-slider-3 — без Cover</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Swiper, 3 слайда на десктопе, 1 на мобильном. Пагинация + стрелки.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-slider-3","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-3">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 1</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 1</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 2</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 2</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 3</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 3</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 4</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 4</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 5</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 5</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 6</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 6</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:spacer {"height":"40px"} -->
<div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">6. gbm-slider-mob — только на мобильном</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>На десктопе — обычный flex ряд. На мобильном — Swiper слайдер.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-slider-mob","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-mob">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 1</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 1</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 2</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 2</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 3</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Описание 3</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:spacer {"height":"40px"} -->
<div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">7. gbm-scroll — CSS скролл 75%</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Горизонтальный CSS scroll, карточки 75% ширины. Только на мобильном.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-scroll","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-scroll">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 1</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Скролл описание 1</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 2</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Скролл описание 2</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 3</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Скролл описание 3</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка 4</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Скролл описание 4</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:spacer {"height":"40px"} -->
<div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">8. gbm-scroll-sm — мини-скролл 40%</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>CSS scroll с карточками 40% ширины. Только на мобильном.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-scroll-sm","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-scroll-sm">
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">Партнёр 1</h4>
<!-- /wp:heading -->
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">Партнёр 2</h4>
<!-- /wp:heading -->
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">Партнёр 3</h4>
<!-- /wp:heading -->
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">Партнёр 4</h4>
<!-- /wp:heading -->
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">Партнёр 5</h4>
<!-- /wp:heading -->
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">Партнёр 6</h4>
<!-- /wp:heading -->
</div>
<!-- /wp:group -->';

// Remove old content from "После Cover" onward
$search = '<!-- wp:spacer {"height":"40px"} --><div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div><!-- /wp:spacer -->

<!-- wp:heading --><h2 class="wp-block-heading">После Cover — обычный контент</h2><!-- /wp:heading -->';

$pos = strpos($content, $search);
if ($pos !== false) {
    // Remove everything from the spacer onward (which includes the "После Cover" content that was previously appended)
    $content = substr($content, 0, $pos);
    echo "Trimmed at $pos (После Cover removed)\n";
} else {
    echo "Search not found - trying alternative\n";
    // Try without the spacer
    $search2 = '<h2 class="wp-block-heading">После Cover — обычный контент</h2>';
    $pos2 = strpos($content, $search2);
    if ($pos2 !== false) {
        $content = substr($content, 0, $pos2 - 200); // Go back a bit to catch the spacer
        $last_spacer = strrpos($content, '<!-- wp:spacer');
        if ($last_spacer !== false) {
            $content = substr($content, 0, $last_spacer);
        }
        echo "Trimmed via alternative at $pos2\n";
    } else {
        echo "Still not found - appending\n";
    }
}

// Append new sections
$content .= $new_sections;

// Update post
wp_update_post([
    'ID' => $post_id,
    'post_title' => 'Тест слайдеров — все режимы',
    'post_content' => $content,
    'post_name' => 'test-sliders-all-modes'
]);

$final = get_post($post_id)->post_content;
echo "=== RESULT ===\n";
echo "Final size: " . strlen($final) . " chars\n";
echo "После Cover present: " . (strpos($final, 'После Cover') !== false ? 'YES' : 'removed') . "\n";
echo "Sections 3-8 present: " . (strpos($final, '3. gbm-slider') !== false ? 'YES' : 'NO') . "\n";
echo "gbm-slider: " . substr_count($final, 'gbm-slider') . "\n";
echo "gbm-slider-2: " . substr_count($final, 'gbm-slider-2') . "\n";
echo "gbm-slider-3: " . substr_count($final, 'gbm-slider-3') . "\n";
echo "gbm-slider-mob: " . substr_count($final, 'gbm-slider-mob') . "\n";
echo "gbm-scroll: " . substr_count($final, 'gbm-scroll') . "\n";
echo "gbm-scroll-sm: " . substr_count($final, 'gbm-scroll-sm') . "\n";
?>
