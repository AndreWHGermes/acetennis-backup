<?php
require '/var/www/html/wp-load.php';
$p = get_post(5);
$c = $p->post_content;
// Find gbm-reviews block
$start = strpos($c, 'gbm-reviews');
if ($start !== false) {
    $before = max(0, $start - 200);
    echo substr($c, $before, 1200) . "\n";
} else {
    echo "gbm-reviews not found\n";
    // Show first section with a grid
    $grid = strpos($c, 'is-layout-grid');
    if ($grid !== false) {
        echo "Found grid at $grid\n";
        echo substr($c, max(0, $grid - 300), 1000) . "\n";
    }
}
