<?php
require "/var/www/html/wp-load.php";

// Check what classes save() produces for accordion
$bare = <<<HTML
<!-- wp:accordion {"autoclose":true} -->
<div class="wp-block-accordion"></div>
<!-- /wp:accordion -->
HTML;
$b = parse_blocks($bare);
echo "Save innerHTML: " . json_encode($b[0]["innerHTML"]) . "\n";
echo "Has is-layout-flow: " . (strpos($b[0]["innerHTML"], "is-layout-flow") !== false ? "YES" : "NO") . "\n";
echo "Has data-wp: " . (strpos($b[0]["innerHTML"], "data-wp") !== false ? "YES" : "NO") . "\n";

// Compare with stored
$c = get_post(60)->post_content;
preg_match("/<!-- wp:accordion.*?<!-- \/wp:accordion -->/s", $c, $m);
$stored = parse_blocks($m[0]);
echo "\nStored innerHTML: " . json_encode($stored[0]["innerHTML"]) . "\n";
echo "Has is-layout-flow: " . (strpos($stored[0]["innerHTML"], "is-layout-flow") !== false ? "YES" : "NO") . "\n";
echo "Has data-wp: " . (strpos($stored[0]["innerHTML"], "data-wp") !== false ? "YES" : "NO") . "\n";
echo "\nMatch: " . ($b[0]["innerHTML"] === $stored[0]["innerHTML"] ? "YES" : "NO") . "\n";
