<?php
require "/var/www/html/wp-load.php";
$post = get_post(87);
$content = $post->post_content;
// Find buttons blocks
$blocks = parse_blocks($content);
echo "=== Button blocks in page 87 ===\n";
function find_buttons($blocks, $depth=0) {
    foreach ($blocks as $b) {
        if ($b['blockName'] === 'core/button' || $b['blockName'] === 'core/buttons') {
            $indent = str_repeat("  ", $depth);
            $name = $b['blockName'];
            $attrs = json_encode($b['attrs'] ?? []);
            echo "{$indent}{$name} attrs={$attrs}\n";
        }
        if (!empty($b['innerBlocks'])) {
            find_buttons($b['innerBlocks'], $depth+1);
        }
    }
}
find_buttons($blocks);
echo "\n--- Raw outline matches ---\n";
preg_match_all('/<!-- wp:button[^>]*is-style-outline[^>]*-->.*?<!-- \/wp:button -->/s', $content, $matches);
foreach ($matches[0] as $i => $m) {
    echo "Match $i: " . substr($m, 0, 200) . "\n";
}
echo "\nDone.\n";
