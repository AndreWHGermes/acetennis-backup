<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

// Step 1: Put the wrapper HTML back
$c = preg_replace(
    '/<!-- wp:accordion \{"autoclose":true\} -->\s*(<!-- wp:accordion-item)/s',
    '<!-- wp:accordion {"autoclose":true} -->' . "\n" . '<div class="wp-block-accordion" data-wp-interactive="core/accordion">' . "\n" . '$1',
    $c
);

// Step 2: Close the wrapper after last /wp:accordion-item
$c = preg_replace(
    '/<!-- \/wp:accordion-item -->\s*<!-- \/wp:accordion -->/s',
    '<!-- /wp:accordion-item -->' . "\n" . '</div>' . "\n" . '<!-- /wp:accordion -->',
    $c
);

$r = wp_update_post(wp_slash(['ID' => 60, 'post_content' => $c]));
echo is_wp_error($r) ? "ERR: " . $r->get_error_message() : "OK";
echo "\n";

// Verify
$v = get_post(60)->post_content;
preg_match("/<!-- wp:accordion.*?<!-- \/wp:accordion -->/s", $v, $m);
echo substr($m[0], 0, 300) . "\n";
$b = parse_blocks($m[0]);
echo "innerBlocks: " . count($b[0]["innerBlocks"]) . "\n";
echo "Has data-wp-interactive: " . (strpos($b[0]["innerHTML"], "data-wp-interactive") !== false ? "YES" : "NO") . "\n";
