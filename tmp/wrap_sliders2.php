<?php
require_once '/var/www/html/wp-load.php';
$post = get_post(111);
$blocks = parse_blocks($post->post_content);

$colors = [
    ['slug' => 'accent', 'label' => 'Teal'],
    ['slug' => 'vivid-cyan-blue', 'label' => 'Cyan'],
    ['slug' => 'vivid-purple', 'label' => 'Purple'],
];

$count = 0;
foreach ($blocks as $i => $b) {
    if ($b['blockName'] !== 'core/heading') continue;
    $html = $b['innerHTML'] ?? '';
    if (strpos($html, 'Слайдер') === false) continue;
    // Found slider heading, next block should be group
    $nextIdx = $i + 1;
    if (!isset($blocks[$nextIdx]) || $blocks[$nextIdx]['blockName'] !== 'core/group') {
        // Try skipping a separator
        if (isset($blocks[$i + 2]) && $blocks[$i + 2]['blockName'] === 'core/group') {
            $nextIdx = $i + 2;
        } else {
            continue;
        }
    }
    
    $c = $colors[$count % count($colors)];
    $cover = [
        'blockName' => 'core/cover',
        'attrs' => [
            'overlayColor' => $c['slug'],
            'dimRatio' => 20,
            'minHeight' => 300,
            'align' => 'full',
            'tagName' => 'div',
        ],
        'innerBlocks' => [
            $blocks[$i],
            $blocks[$nextIdx],
        ],
        'innerHTML' => '',
        'innerContent' => [],
    ];
    
    $blocks[$i] = $cover;
    unset($blocks[$nextIdx]);
    $count++;
}

$blocks = array_values($blocks);
$newContent = serialize_blocks($blocks);
$updated = wp_update_post(['ID' => 111, 'post_content' => $newContent]);
echo "Updated: " . ($updated ? 'YES' : 'NO') . "\n";
echo "Covers created: $count\n";
