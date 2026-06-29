<?php
require_once '/var/www/html/wp-load.php';

$post_id = 159;
$post = get_post($post_id);
$content = $post->post_content;

// Read the reference sections from file
$new_sections = file_get_contents('/tmp/new_sections.txt');

// Find and remove everything from "После Cover" to the spacer after it
// The structure is: spacer (40px) + heading + paragraph
$old_part = '<!-- wp:spacer {"height":"40px"} --><div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div><!-- /wp:spacer -->

<!-- wp:heading --><h2 class="wp-block-heading">После Cover — обычный контент</h2><!-- /wp:heading -->
<!-- wp:paragraph --><p>Этот текст вне Cover блока, для сравнения.</p><!-- /wp:para';

$pos = strpos($content, $old_part);
if ($pos !== false) {
    $content = substr_replace($content, $new_sections, $pos, strlen($old_part));
    echo "Old block replaced at position $pos\n";
} else {
    echo "WARN: Old block STILL not found!\n";
    // Try to find the end of the last cover and append
    $end_cover = strrpos($content, '<!-- /wp:cover -->');
    if ($end_cover !== false) {
        $content = substr($content, 0, $end_cover + 19) . $new_sections;
        echo "Appended after last Cover at $end_cover\n";
    } else {
        $content .= $new_sections;
        echo "Appended at end\n";
    }
}

// Update post
wp_update_post([
    'ID' => $post_id,
    'post_title' => 'Тест слайдеров — все режимы',
    'post_content' => $content,
    'post_name' => 'test-sliders-all-modes'
]);

echo "Final size: " . strlen($content) . " chars\n";
echo "Sections found:\n";
echo "  After Cover (new): " . (strpos($content, 'После Cover') !== false ? 'YES (STILL THERE!)' : 'removed') . "\n";
echo "  gbm-slider: " . substr_count($content, 'gbm-slider') . "\n";
echo "  gbm-slider-2: " . substr_count($content, 'gbm-slider-2') . "\n";
echo "  gbm-slider-3: " . substr_count($content, 'gbm-slider-3') . "\n";
echo "  gbm-slider-mob: " . substr_count($content, 'gbm-slider-mob') . "\n";
echo "  gbm-scroll: " . substr_count($content, 'gbm-scroll') . "\n";
echo "  gbm-scroll-sm: " . substr_count($content, 'gbm-scroll-sm') . "\n";
?>
