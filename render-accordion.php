<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;
preg_match("/<!-- wp:accordion.*?<!-- \/wp:accordion -->/s", $c, $m);
$rendered = do_blocks($m[0]);
preg_match("/<div class=\"(.*?)\">/s", $rendered, $cm);
echo "Rendered class: " . ($cm[1] ?? "?") . "\n";
echo "First 400: " . substr($rendered, 0, 400) . "\n";
