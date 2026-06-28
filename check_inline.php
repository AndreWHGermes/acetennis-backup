<?php
require '/var/www/html/wp-load.php';
global $wp_styles;
if (isset($wp_styles->registered['bm-theme-buttons'])) {
    echo "bm-theme-buttons registered: YES\n";
    echo "Deps: " . implode(',', $wp_styles->registered['bm-theme-buttons']->deps) . "\n";
    if (isset($wp_styles->registered['bm-theme-buttons']->extra['after'])) {
        $extra = $wp_styles->registered['bm-theme-buttons']->extra['after'];
        echo "Extra count: " . count($extra) . "\n";
        echo "First extra length: " . strlen($extra[0]) . "\n";
        echo "First extra (first 200 chars):\n" . substr($extra[0], 0, 200) . "\n";
        // Check for !important
        if (strpos($extra[0], '!important') !== false) {
            echo "HAS !important: YES\n";
        } else {
            echo "HAS !important: NO - THIS IS THE BUG!\n";
        }
    } else {
        echo "NO EXTRA STYLES - inline CSS not added!\n";
    }
} else {
    echo "bm-theme-buttons: NOT REGISTERED\n";
    // List all registered button-related styles
    foreach ($wp_styles->registered as $handle => $obj) {
        if (strpos($handle, 'button') !== false || strpos($handle, 'outline') !== false) {
            echo "  Found: $handle\n";
        }
    }
}
