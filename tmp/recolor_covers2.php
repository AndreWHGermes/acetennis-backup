<?php
require_once '/var/www/html/wp-load.php';

$post = get_post(111);
$content = $post->post_content;

$blocks = parse_blocks($content);
$coverCount = 0;

// Use WordPress palette colors
$colors = [
    ['slug' => 'accent', 'label' => 'teal'],
    ['slug' => 'vivid-cyan-blue', 'label' => 'cyan'],
    ['slug' => 'vivid-purple', 'label' => 'purple'],
    ['slug' => 'luminous-vivid-orange', 'label' => 'orange'],
];

function recolorCovers($blocks, &$coverCount, $colors) {
    foreach ($blocks as &$block) {
        if ($block['blockName'] === 'core/cover') {
            $idx = $coverCount % count($colors);
            $color = $colors[$idx];
            
            // Set overlay color from palette
            $block['attrs']['overlayColor'] = $color['slug'];
            // Remove custom overlay color if set
            unset($block['attrs']['customOverlayColor']);
            // Keep gradient, just change the overlay color
            unset($block['attrs']['backgroundColor']);
            unset($block['attrs']['customBackgroundColor']);
            // Set dim ratio to 30 (lighter overlay)
            $block['attrs']['dimRatio'] = 30;
            
            $coverCount++;
        }
        if (!empty($block['innerBlocks'])) {
            $block['innerBlocks'] = recolorCovers($block['innerBlocks'], $coverCount, $colors);
        }
    }
    return $blocks;
}

$blocks = recolorCovers($blocks, $coverCount, $colors);
$newContent = serialize_blocks($blocks);
$updated = wp_update_post(['ID' => 111, 'post_content' => $newContent]);

echo "Cover blocks: $coverCount\n";
echo "Updated: " . ($updated ? "YES" : "NO") . "\n";

// Show what we did
foreach ($blocks as $b) {
    if ($b['blockName'] === 'core/columns' && !empty($b['innerBlocks'])) {
        foreach ($b['innerBlocks'] as $col) {
            if (!empty($col['innerBlocks'])) {
                foreach ($col['innerBlocks'] as $inner) {
                    if ($inner['blockName'] === 'core/cover') {
                        echo "Cover: overlayColor=" . ($inner['attrs']['overlayColor'] ?? 'none') . " dimRatio=" . ($inner['attrs']['dimRatio'] ?? 'default') . "\n";
                    }
                }
            }
        }
    }
}
