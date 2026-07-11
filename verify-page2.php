<?php
require '/var/www/html/wp-load.php';

$p = get_post(41);
$c = $p->post_content;

// Show all unique block names used
$blocks = parse_blocks($c);
$names = [];
foreach ($blocks as $b) {
    $n = $b['blockName'] ?? 'freeform';
    $names[$n] = ($names[$n] ?? 0) + 1;
}
echo "=== Block types used ===\n";
foreach ($names as $name => $count) {
    echo "  $name: $count\n";
}

// Find the slider group block
echo "\n=== Searching for gbm-slider-3 ===\n";
$found = 0;
foreach ($blocks as $i => $b) {
    // Check in HTML comments
    $search = $b['innerContent'] ?? [];
    foreach ($search as $ic) {
        if (is_string($ic) && strpos($ic, 'gbm-slider-3') !== false) {
            echo "Block #$i innerContent has gbm-slider-3\n";
            $found++;
        }
    }
    // Check innerHTML
    if (is_string($b['innerHTML']) && strpos($b['innerHTML'], 'gbm-slider-3') !== false) {
        echo "Block #$i innerHTML has gbm-slider-3\n";
        $found++;
    }
}
if (!$found) echo "NOT FOUND in parsed blocks - check raw content\n";

// Show raw content around gbm-slider-3
$pos = strpos($c, 'gbm-slider-3');
if ($pos !== false) {
    echo "\n=== Raw content around gbm-slider-3 ===\n";
    echo substr($c, max(0, $pos - 100), 300) . "\n";
}

// Show content around className card
$pos2 = strpos($c, 'card');
if ($pos2 !== false) {
    echo "\n=== Raw content around 'card' ===\n";
    echo substr($c, max(0, $pos2 - 50), 200) . "\n";
}

echo "\nDONE\n";
