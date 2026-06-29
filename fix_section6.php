<?php
// Read current content from stdin
$content = file_get_contents('php://stdin');

// Old section 6 - broken structure
$old_section = <<<'OLD'
<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">6. gbm-slider-mob — только на мобильном</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>На десктопе — обычный flex ряд. На мобильном — Swiper слайдер.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-slider-mob swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-mob swiper">
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <!-- wp:image {"sizeSlug":"medium_large","linkDestination":"none"} -->
  <figure class="wp-block-image size-medium_large">
    <img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt="" class="wp-image-90" />
  </figure>
  <!-- /wp:image -->
  <div class="card-body">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">Мобильность</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph -->
    <p>Работайте из любой точки мира с любого устройства.</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:group -->
<!-- wp:cover {"url":"http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg","dimRatio":40,"minHeight":250,"align":"","style":{"color":{"duotone":["#0d9488","#ffffff"]}},"tagName":"div"} -->
<div class="wp-block-cover" style="min-height:250px">
  <span aria-hidden="true" class="wp-block-cover__background has-background-dim-40 has-background-dim"></span>
  <img class="wp-block-cover__image-background" alt="" src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" data-object-fit="cover" />
  <div class="wp-block-cover__inner-container">
    <!-- wp:paragraph {"align":"center","style":{"color":{"text":"#ffffff"}},"fontSize":"large"} -->
    <p class="has-text-align-center has-large-font-size" style="color:#ffffff">Доступность</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:cover -->
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <div class="card-body">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">Простота</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph -->
    <p>Интуитивно понятный интерфейс без сложного обучения.</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
OLD;

// New section 6 - correct structure
$new_section = <<<'NEW'
<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">6. gbm-slider-mob — только на мобильном</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>На десктопе — CSS grid (3 колонки). На мобильном — Swiper слайдер.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-slider-mob","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-mob">
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <!-- wp:image {"sizeSlug":"medium_large","linkDestination":"none"} -->
  <figure class="wp-block-image size-medium_large"><img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt=""/></figure>
  <!-- /wp:image -->
  <div class="card-body">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">Мобильность</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph -->
    <p>Работает на всех устройствах</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <div class="card-body">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">Доступность</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph -->
    <p>Интуитивный интерфейс</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <div class="card-body">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">Простота</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph -->
    <p>Быстрый старт</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
NEW;

// Count occurrences
$count = substr_count($content, $old_section);
fwrite(STDERR, "Found old section $count times\n");

if ($count === 0) {
    // Try to find without the cover block - maybe structure is slightly different
    fwrite(STDERR, "ERROR: Old section not found exactly. Trying to find section 6 heading...\n");
    if (strpos($content, '6. gbm-slider-mob') !== false) {
        fwrite(STDERR, "Section 6 heading found but exact block differs.\n");
    }
    exit(1);
}

$new_content = str_replace($old_section, $new_section, $content);

// Verify
$verify_count = substr_count($new_content, $old_section);

if ($verify_count > 0) {
    fwrite(STDERR, "ERROR: Replacement failed - old content still present $verify_count times\n");
    exit(1);
}

// Verify new content has the right structure
$has_gbm_slider_mob = strpos($new_content, 'gbm-slider-mob');
if ($has_gbm_slider_mob === false) {
    fwrite(STDERR, "ERROR: New content missing gbm-slider-mob class\n");
    exit(1);
}

// Verify the new structure has no "swiper" class on the outer group
$has_swiper_on_outer = strpos($new_content, 'gbm-slider-mob swiper');
if ($has_swiper_on_outer !== false) {
    fwrite(STDERR, "ERROR: New content still has 'swiper' on outer gbm-slider-mob\n");
    exit(1);
}

fwrite(STDERR, "SUCCESS: Replacement verified. Content length: " . strlen($new_content) . " chars\n");
echo $new_content;
