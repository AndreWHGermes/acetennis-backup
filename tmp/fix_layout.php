<?php
require_once '/var/www/html/wp-load.php';

$post = get_post(111);
$content = $post->post_content;

// Count replacements
$count = 0;

// Replace constrained layout for gbm-slider blocks
$content = preg_replace(
    '/"className":"(gbm-slider[^"]*)","layout":{"type":"constrained"}/',
    '"className":"$1","layout":{"type":"flex","flexWrap":"nowrap"}',
    $content,
    -1,
    $count
);

$updated = wp_update_post(['ID' => 111, 'post_content' => $content]);

echo "Updated: " . ($updated ? "YES" : "NO") . "\n";
echo "Replacements: $count\n";
