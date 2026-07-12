<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

// Extract just the accordion section, re-parse and re-serialize via WP
preg_match("/<!-- wp:accordion.*?<!-- \/wp:accordion -->/s", $c, $m);
$old_accordion = $m[0];

// Use WP's own block parser to get a clean tree, then serialize back
$blocks = parse_blocks($old_accordion);
// Let WP serialize it properly
$clean = serialize_blocks($blocks);

echo "Old len: " . strlen($old_accordion) . "\n";
echo "Clean len: " . strlen($clean) . "\n";
echo "Diff: " . ($old_accordion === $clean ? "NONE" : "DIFFERENT") . "\n";

// Show first 200 chars of each
echo "\nOld start: " . substr($old_accordion, 0, 200) . "\n\n";
echo "Clean start: " . substr($clean, 0, 200) . "\n\n";

// Replace and save
$new = str_replace($old_accordion, $clean, $c);
$r = wp_update_post(wp_slash(['ID' => 60, 'post_content' => $new]));
echo is_wp_error($r) ? "ERR" : "OK";
echo "\n";
