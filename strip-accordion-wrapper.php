<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

// Remove wrapper HTML from accordion - save() returns null for interactive dynamic blocks
// Keep only block comments with inner blocks
$c = preg_replace(
    '/<!-- wp:accordion \{"autoclose":true\} -->\n<div class="wp-block-accordion">\n(.*?)\n<\/div>\n<!-- \/wp:accordion -->/s',
    '<!-- wp:accordion {"autoclose":true} -->' . "\n" . '$1' . "\n" . '<!-- /wp:accordion -->',
    $c
);

wp_update_post(wp_slash(['ID' => 60, 'post_content' => $c]));
echo "Done\n";

// Verify
$v = get_post(60)->post_content;
preg_match("/<!-- wp:accordion.*?<!-- \/wp:accordion -->/s", $v, $m);
echo substr($m[0], 0, 400) . "\n...\n";
$b = parse_blocks($m[0]);
echo "innerHTML len: " . strlen($b[0]["innerHTML"] ?? "") . "\n";
echo "innerBlocks: " . count($b[0]["innerBlocks"] ?? []) . "\n";
