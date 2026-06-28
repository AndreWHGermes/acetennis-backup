<?php
require_once '/var/www/html/wp-load.php';

$post = get_post(111);
$content = $post->post_content;
$blocks = parse_blocks($content);

// Find slider sections by index
$sliderBlocks = [];
$sliderTitles = [];
foreach ($blocks as $i => $b) {
    if ($b['blockName'] === 'core/heading' && strpos($b['innerHTML'] ?? '', 'Слайдер') !== false) {
        $sliderTitles[$i] = $b;
    }
}

// Get heading + next block pairs
$pairs = [];
$headingIndices = array_keys($sliderTitles);
foreach ($headingIndices as $idx) {
    if (isset($blocks[$idx + 1]) && $blocks[$idx + 1]['blockName'] === 'core/group') {
        $pairs[] = ['heading' => $idx, 'group' => $idx + 1];
    }
}

echo "Found slider pairs: " . count($pairs) . "\n";
foreach ($pairs as $p) {
    echo "  Heading index {$p['heading']}: " . strip_tags($blocks[$p['heading']]['innerHTML'] ?? '') . "\n";
}

// Colors for cover blocks
$colors = [
    ['slug' => 'accent', 'label' => 'Teal'],
    ['slug' => 'vivid-cyan-blue', 'label' => 'Cyan'],
    ['slug' => 'vivid-purple', 'label' => 'Purple'],
];

// Wrap each pair in a cover block
// We need to replace the heading + group with a cover block containing both
foreach ($pairs as $pi => $p) {
    $color = $colors[$pi % count($colors)];
    
    // Create a cover block container
    $coverBlock = [
        'blockName' => 'core/cover',
        'attrs' => [
            'overlayColor' => $color['slug'],
            'dimRatio' => 30,
            'minHeight' => 300,
            'align' => 'full',
            'tagName' => 'div',
        ],
        'innerBlocks' => [
            $blocks[$p['heading']],  // heading
            $blocks[$p['group']],    // group slider
        ],
        'innerHTML' => '',
        'innerContent' => [],
    ];
    
    // Replace heading and group with cover block
    $blocks[$p['heading']] = $coverBlock;
    unset($blocks[$p['group']]);
}

// Reset array keys
$blocks = array_values($blocks);

$newContent = serialize_blocks($blocks);
$updated = wp_update_post(['ID' => 111, 'post_content' => $newContent]);

echo "Post updated: " . ($updated ? "YES" : "NO") . "\n";
echo "Total blocks after: " . count($blocks) . "\n";
