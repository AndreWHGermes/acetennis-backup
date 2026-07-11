<?php
require '/var/www/html/wp-load.php';

$p = get_post(41);
$c = $p->post_content;

echo "=== Content checks ===\n";
echo "Length: " . strlen($c) . " chars\n";
echo "Contains 'card': " . (strpos($c, 'card') !== false ? "YES" : "NO") . "\n";
echo "Contains 'gbm-slider-3': " . (strpos($c, 'gbm-slider-3') !== false ? "YES" : "NO") . "\n";
echo "Contains 'className': " . (strpos($c, 'className') !== false ? "YES" : "NO") . "\n";
echo "Contains 'layout': " . (strpos($c, 'layout') !== false ? "YES" : "NO") . "\n";

$blocks = parse_blocks($c);
echo "\nTotal blocks: " . count($blocks) . "\n";

// Find grid blocks with cards
foreach ($blocks as $i => $b) {
    if ($b['blockName'] === 'core/group' && !empty($b['attrs']['layout']['type']) && $b['attrs']['layout']['type'] === 'grid') {
        echo "\nGrid block #$i:\n";
        echo "  layout: " . json_encode($b['attrs']['layout'], JSON_UNESCAPED_UNICODE) . "\n";
        echo "  className: " . ($b['attrs']['className'] ?? 'none') . "\n";
        echo "  innerBlocks: " . count($b['innerBlocks']) . "\n";
        if (!empty($b['innerBlocks'])) {
            $ib = $b['innerBlocks'][0];
            echo "  First child: " . $ib['blockName'] . "\n";
            echo "  Child attrs: " . json_encode($ib['attrs'], JSON_UNESCAPED_UNICODE) . "\n";
        }
        $found_grid = true;
        break;
    }
}

// Check if any block has gbm-slider-3
$has_slider = false;
foreach ($blocks as $i => $b) {
    if ($b['blockName'] === 'core/group') {
        $cn = $b['attrs']['className'] ?? '';
        if (strpos($cn, 'gbm-slider') !== false) {
            echo "\nSlider block #$i: className=" . $cn . "\n";
            $has_slider = true;
        }
    }
}
if (!$has_slider) echo "\nNo gbm-slider blocks found.\n";

echo "\nDONE\n";
