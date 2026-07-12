<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;
$pos = strpos($c, "помогаем развивать");
if ($pos === false) { echo "NOT FOUND\n"; exit; }
$start = strrpos(substr($c, 0, $pos), "<!-- wp:cover");
$after = substr($c, $start);
$next_cover = strpos($after, "<!-- wp:cover", 5);
echo "=== SECTION ===\n";
echo $next_cover !== false ? substr($after, 0, $next_cover) : $after;
echo "\n=== NEXT ===\n";
if ($next_cover !== false) echo substr($after, $next_cover, 600);
