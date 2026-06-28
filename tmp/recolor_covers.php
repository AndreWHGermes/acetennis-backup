<?php
require_once '/var/www/html/wp-load.php';

$post = get_post(111);
$content = $post->post_content;

// Find all cover blocks and count them
$blocks = parse_blocks($content);
$coverCount = 0;

// Available colors
$colors = ['#0d9488', '#0891b2', '#7c3aed', '#dc2626', '#d97706', '#059669'];

function recolorCovers($blocks, &$coverCount, $colors) {
    foreach ($blocks as &$block) {
        if ($block['blockName'] === 'core/cover') {
            $idx = $coverCount % count($colors);
            $block['attrs']['customOverlayColor'] = $colors[$idx];
            // Remove gradient if set
            unset($block['attrs']['gradient']);
            unset($block['attrs']['customGradient']);
            $coverCount++;
        }
        if (!empty($block['innerBlocks'])) {
            $block['innerBlocks'] = recolorCovers($block['innerBlocks'], $coverCount, $colors);
        }
    }
    return $blocks;
}

$blocks = recolorCovers($blocks, $coverCount, $colors);

// Serialize back
$newContent = serialize_blocks($blocks);

$updated = wp_update_post(['ID' => 111, 'post_content' => $newContent]);

echo "Cover blocks found: $coverCount\n";
echo "Post updated: " . ($updated ? "YES" : "NO") . "\n";
