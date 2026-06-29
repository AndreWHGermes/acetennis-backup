#!/usr/bin/env python3
"""Update WordPress page 159 - insert Cover block with free slider."""
import sys

# The marker we're searching for - the heading we need to insert before
marker = '<!-- wp:spacer {"height":"40px"} --><div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div><!-- /wp:spacer -->\n\n<!-- wp:heading --><h2 class="wp-block-heading">После Cover — обычный контент</h2>'

# The new Cover block to insert
new_cover = """<!-- wp:cover {"overlayColor":"accent","style":{"color":{"gradient":"linear-gradient(135deg,#ccfbf1 0%,#e0f2fe 100%)"}},"dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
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
<!-- /wp:cover -->"""

# The replacement: new_cover + marker (so it's inserted BEFORE the marker)
replacement = new_cover + "\n\n" + marker

# Build the PHP script that does str_replace and wp-cli update
php_script = '''<?php
// Read current content
$content = shell_exec('wp post get 159 --field=content --path=/var/www/html --allow-root 2>/dev/null');
if (!$content) {
    die("Failed to get post content\\n");
}

// Define marker and replacement
$marker = <<<'MARKER'
<!-- wp:spacer {"height":"40px"} --><div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div><!-- /wp:spacer -->

<!-- wp:heading --><h2 class="wp-block-heading">После Cover — обычный контент</h2>
MARKER;

$new_cover = <<<'COVER'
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
COVER;

// Check if marker exists
if (strpos($content, $marker) === false) {
    // Try without the spacer
    $alt_marker = '<!-- wp:heading --><h2 class="wp-block-heading">После Cover — обычный контент</h2>';
    if (strpos($content, $alt_marker) !== false) {
        $new_content = str_replace($alt_marker, $new_cover . "\n\n" . $alt_marker, $content);
        echo "Used alt marker\\n";
    } else {
        echo "ERROR: Marker not found\\n";
        exit(1);
    }
} else {
    $new_content = str_replace($marker, $new_cover . "\n\n" . $marker, $content);
    echo "Used main marker\\n";
}

// Save updated content
$tmpfile = tempnam(sys_get_temp_dir(), 'wp_');
file_put_contents($tmpfile, $new_content);
echo "Written " . strlen($new_content) . " chars to $tmpfile\\n";

// Update via wp-cli
$cmd = 'wp post update 159 ' . $tmpfile . ' --path=/var/www/html --allow-root 2>&1';
$output = shell_exec($cmd);
echo "Update result: " . ($output ? trim($output) : 'OK') . "\\n";

// Verify
$verify = shell_exec('wp post get 159 --field=content --path=/var/www/html --allow-root 2>/dev/null');
echo "Verify length: " . strlen($verify) . "\\n";
echo "Has gbm-slider-free: " . (strpos($verify, 'gbm-slider-free') !== false ? 'YES' : 'NO') . "\\n";
echo "Has Cover+Free: " . (strpos($verify, 'Cover + Free-слайдер') !== false ? 'YES' : 'NO') . "\\n";
echo "Length > 1000: " . (strlen($verify) > 1000 ? 'YES' : 'NO') . "\\n";

unlink($tmpfile);
'''

# Write the PHP script to a temp file
with open('/tmp/update_page159.php', 'w') as f:
    f.write(php_script)

print("PHP script written to /tmp/update_page159.php")
print(f"Script size: {len(php_script)} bytes")
