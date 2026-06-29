<?php
// Get the current post content
require_once('/var/www/html/wp-load.php');

$post_id = 159;
$post = get_post($post_id);
$content = $post->post_content;

$free_slider_block = <<<EOT
<!-- wp:cover {"overlayColor":"accent","style":{"color":{"gradient":"linear-gradient(135deg,#ccfbf1 0%,#e0f2fe 100%)"}},"dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:200px">
  <span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span>
  <div class="wp-block-cover__inner-container">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">🎯 Cover + Free-слайдер — свободное листание</h3>
    <!-- /wp:heading -->
    <!-- wp:group {"className":"gbm-slider-free","layout":{"type":"flex","flexWrap":"nowrap"}} -->
    <div class="wp-block-group gbm-slider-free">
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 1</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 1 — свободное листание</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 2</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 2 — инерционное листание</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 3</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 3 — без пагинации</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 4</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 4 — свободный скролл</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 5</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 5 — как scroll но через Swiper</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
    </div>
    <!-- /wp:group -->
  </div>
</div>
<!-- /wp:cover -->
EOT;

$new_content = str_replace($free_slider_block, '', $content);

// Verify the replacement worked
if ($new_content === $content) {
    echo "ERROR: Free-slider block not found! Content unchanged.\n";
    exit(1);
}

// Check that content isn't empty
if (empty(trim($new_content))) {
    echo "ERROR: New content is empty after removal!\n";
    exit(1);
}

echo "Before: " . strlen($content) . " chars\n";
echo "After: " . strlen($new_content) . " chars\n";
echo "Removed: " . (strlen($content) - strlen($new_content)) . " chars\n";

// Update the post
wp_update_post(array(
    'ID' => $post_id,
    'post_content' => $new_content
));

echo "Post " . $post_id . " updated successfully!\n";
echo "New content starts with: " . substr($new_content, 0, 50) . "...\n";
echo "Free-slider present: " . (strpos($new_content, 'gbm-slider-free') !== false ? 'YES' : 'NO') . "\n";
