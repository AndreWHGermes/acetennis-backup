<?php
require_once '/var/www/html/wp-load.php';

// Build a fresh page with proper structure
$content = '';

// ===== INTRO =====
$content .= <<<HTML
<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading">Сетки и карточки — все варианты</h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Демонстрация разных типов сеток и карточек. Картинка одна на всех — stairs-bg.jpg.</p>
<!-- /wp:paragraph -->

<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

HTML;

// ===== SECTION 1: Cover Teal + Grid 2 колонки =====
$section1 = '';
$cards = [
    ['img' => true, 'title' => 'С картинкой сверху', 'desc' => 'Классическая карточка bm-card-stack с изображением 220px сверху, белый фон, тень, подъём при наведении.', 'btn' => 'Подробнее'],
    ['img' => false, 'title' => 'Простая карточка', 'desc' => 'Карточка bm-card-stack без картинки — только текст. Подходит для цифр, списков, преимуществ.', 'btn' => ''],
];
$cards_html = '';
foreach ($cards as $c) {
    $img = $c['img'] ? '<!-- wp:image {"id":90,"sizeSlug":"medium_large","linkDestination":"none"} -->
<figure class="wp-block-image size-medium_large"><img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt="" class="wp-image-90"/></figure>
<!-- /wp:image -->' : '';
    $btn = $c['btn'] ? '<!-- wp:buttons -->
<div class="wp-block-buttons"><!-- wp:button {"className":"is-style-outline"} -->
<div class="wp-block-button is-style-outline"><a class="wp-block-button__link wp-element-button">'.$c['btn'].'</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons -->' : '';
    $cards_html .= <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
$img
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">{$c['title']}</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>{$c['desc']}</p>
<!-- /wp:paragraph -->
$btn</div></div>
<!-- /wp:group -->

CARD;
}

$section1 = <<<HTML
<!-- wp:cover {"overlayColor":"accent","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:200px"><span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span><div class="wp-block-cover__inner-container">

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading" style="color:#fff">1. Сетка 2 колонки — карточки</h2>
<!-- /wp:heading -->

<!-- wp:group {"layout":{"type":"grid"}} -->
<div class="wp-block-group">
$cards_html</div>
<!-- /wp:group -->

</div></div>
<!-- /wp:cover -->

<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

HTML;

$content .= $section1;

// ===== SECTION 2: Cover Cyan + Grid 3 колонки =====
$section2 = '';
$cards3 = [
    ['title' => 'Стек', 'desc' => 'Карточка с картинкой и текстом.'],
    ['title' => 'Градиент', 'desc' => 'От бирюзового к синему.'],
    ['title' => 'Только текст', 'desc' => 'Без картинки, с цифрой.', 'num' => '15+'],
];
$cards3_html = '';
foreach ($cards3 as $c) {
    $num = isset($c['num']) ? '<!-- wp:paragraph {"style":{"typography":{"fontSize":"2rem","fontWeight":"700"}},"textColor":"accent"} -->
<p class="has-accent-color has-text-color" style="font-size:2rem;font-weight:700">'.$c['num'].'</p>
<!-- /wp:paragraph -->' : '';
    $cards3_html .= <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">{$c['title']}</h3>
<!-- /wp:heading -->
$num
<!-- wp:paragraph -->
<p>{$c['desc']}</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

CARD;
}

$section2 = <<<HTML
<!-- wp:cover {"overlayColor":"vivid-cyan-blue","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:200px"><span aria-hidden="true" class="wp-block-cover__background has-vivid-cyan-blue-background-color has-background-dim-20 has-background-dim"></span><div class="wp-block-cover__inner-container">

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading" style="color:#fff">2. Сетка 3 колонки — разные типы</h2>
<!-- /wp:heading -->

<!-- wp:group {"layout":{"type":"grid"}} -->
<div class="wp-block-group">
$cards3_html</div>
<!-- /wp:group -->

</div></div>
<!-- /wp:cover -->

<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

HTML;

$content .= $section2;

// ===== SECTION 3: Cover Purple + Grid 4 колонки =====
$stats = [
    ['num' => '15+', 'label' => 'Лет опыта'],
    ['num' => '500+', 'label' => 'Проектов'],
    ['num' => '98%', 'label' => 'Удовлетворённых'],
    ['num' => '5 лет', 'label' => 'Гарантии'],
];
$stats_html = '';
foreach ($stats as $s) {
    $stats_html .= <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:paragraph {"style":{"typography":{"fontSize":"2.5rem","fontWeight":"700"}},"textColor":"accent"} -->
<p class="has-accent-color has-text-color" style="font-size:2.5rem;font-weight:700">{$s['num']}</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">{$s['label']}</h4>
<!-- /wp:heading --></div></div>
<!-- /wp:group -->

CARD;
}

$section3 = <<<HTML
<!-- wp:cover {"overlayColor":"vivid-purple","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:200px"><span aria-hidden="true" class="wp-block-cover__background has-vivid-purple-background-color has-background-dim-20 has-background-dim"></span><div class="wp-block-cover__inner-container">

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading" style="color:#fff">3. Сетка 4 колонки — цифры/преимущества</h2>
<!-- /wp:heading -->

<!-- wp:group {"layout":{"type":"grid"}} -->
<div class="wp-block-group">
$stats_html</div>
<!-- /wp:group -->

</div></div>
<!-- /wp:cover -->

<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

HTML;

$content .= $section3;

// ===== SECTION 4: Cover Orange + Grid 75/25 =====
$section4 = <<<HTML
<!-- wp:cover {"overlayColor":"luminous-vivid-orange","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:200px"><span aria-hidden="true" class="wp-block-cover__background has-luminous-vivid-orange-background-color has-background-dim-20 has-background-dim"></span><div class="wp-block-cover__inner-container">

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading" style="color:#fff">4. Сетка 75/25</h2>
<!-- /wp:heading -->

<!-- wp:group {"layout":{"type":"grid"}} -->
<div class="wp-block-group">

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<!-- wp:image {"id":90,"sizeSlug":"medium_large","linkDestination":"none"} -->
<figure class="wp-block-image size-medium_large"><img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt="" class="wp-image-90"/></figure>
<!-- /wp:image -->
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Широкая карточка с картинкой</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Занимает 75% ширины. Подходит для выделения главного контента.</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Узкая</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>25% ширины.</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

</div></div>
</div></div>
<!-- /wp:cover -->

<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

HTML;

$content .= $section4;

// ===== SLIDERS (sections 7-9) =====
function makeSliderCard($title, $desc) {
    return <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack"><!-- wp:image {"id":90,"sizeSlug":"medium_large","linkDestination":"none"} -->
<figure class="wp-block-image size-medium_large"><img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt="" class="wp-image-90"/></figure>
<!-- /wp:image -->
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">{$title}</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>{$desc}</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

CARD;
}

$slider7_cards = makeSliderCard('Modern Loft', 'Светлый лофт с панорамными окнами.')
    . makeSliderCard('Scandinavian', 'Скандинавский минимализм. Белый дуб.')
    . makeSliderCard('Art Deco', 'Ар-деко с латунью и мрамором.');

$slider8_cards = '';
foreach (['A','B','C','D','E'] as $l) {
    $slider8_cards .= makeSliderCard("Проект $l", "Описание проекта $l.");
}

$slider9_cards = '';
foreach (['A'=>'Дуб, ковка','B'=>'Мрамор, латунь','C'=>'Красное дерево','D'=>'Оникс, стекло','E'=>'Массив дуба'] as $k=>$v) {
    $slider9_cards .= makeSliderCard("Премиум $k", $v);
}

$sliders = <<<HTML

<!-- wp:heading -->
<h2 class="wp-block-heading">7. Слайдер gbm-slider</h2>
<!-- /wp:heading -->
<!-- wp:group {"className":"gbm-slider swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider swiper">
$slider7_cards</div>
<!-- /wp:group -->

<!-- wp:separator --><hr class="wp-block-separator has-alpha-channel-opacity"/><!-- /wp:separator -->

<!-- wp:heading -->
<h2 class="wp-block-heading">8. Слайдер gbm-slider-2</h2>
<!-- /wp:heading -->
<!-- wp:group {"className":"gbm-slider-2 swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-2 swiper">
$slider8_cards</div>
<!-- /wp:group -->

<!-- wp:separator --><hr class="wp-block-separator has-alpha-channel-opacity"/><!-- /wp:separator -->

<!-- wp:heading -->
<h2 class="wp-block-heading">9. Слайдер gbm-slider-3</h2>
<!-- /wp:heading -->
<!-- wp:group {"className":"gbm-slider-3 swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-3 swiper">
$slider9_cards</div>
<!-- /wp:group -->

<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

HTML;

$content .= $sliders;

// ===== SCROLL sections (10-11) =====
function makeScrollCard($title, $desc) {
    return <<<CARD
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack"><div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">{$title}</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>{$desc}</p>
<!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

CARD;
}

$scroll_cards = '';
foreach (['Карточка 1'=>'Описание 1','Карточка 2'=>'Описание 2','Карточка 3'=>'Описание 3','Карточка 4'=>'Описание 4'] as $k=>$v) {
    $scroll_cards .= makeScrollCard($k, $v);
}
$mini_cards = '';
foreach (['Партнёр 1'=>'Материалы','Партнёр 2'=>'Фурнитура','Партнёр 3'=>'Монтаж','Партнёр 4'=>'Дизайн','Партнёр 5'=>'Доставка'] as $k=>$v) {
    $mini_cards .= makeScrollCard($k, $v);
}

$scrolls = <<<HTML

<!-- wp:heading -->
<h2 class="wp-block-heading">10. Горизонтальный скролл gbm-scroll</h2>
<!-- /wp:heading -->
<!-- wp:group {"className":"gbm-scroll","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-scroll">
$scroll_cards</div>
<!-- /wp:group -->

<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->

<!-- wp:heading -->
<h2 class="wp-block-heading">11. Мини-скролл gbm-scroll-sm (40%)</h2>
<!-- /wp:heading -->
<!-- wp:group {"className":"gbm-scroll-sm","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-scroll-sm">
$mini_cards</div>
<!-- /wp:group -->

HTML;

$content .= $scrolls;

// Create new page
$new_id = wp_insert_post([
    'post_title' => 'Тестовая — новая структура',
    'post_content' => $content,
    'post_status' => 'publish',
    'post_type' => 'page',
]);

echo "New page ID: " . ($new_id ?: 'FAILED') . "\n";
echo "Content size: " . strlen($content) . "\n";
echo "URL: http://91.132.57.16:8095/?page_id=" . $new_id . "\n";
