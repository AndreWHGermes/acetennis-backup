<?php
require "/var/www/html/wp-load.php";

$raw = get_post(60)->post_content;

// Find 3rd cover section (Правильная техника)
$pos = 0;
$cover_count = 0;
while ($cover_count < 3) {
    $pos = strpos($raw, "<!-- wp:cover", $pos);
    if ($pos === false) break;
    $cover_count++;
    if ($cover_count == 3) break;
    $pos++;
}

$cover_end = strpos($raw, "<!-- /wp:cover -->", $pos);
$cover_section = substr($raw, $pos, $cover_end - $pos + 20);

echo "=== Third cover section (len=" . strlen($cover_section) . ") ===\n";
echo $cover_section . "\n\n";

// Parse and compare
$b3 = parse_blocks($cover_section);
echo "=== Parsed ===\n";
echo "blockName: " . $b3[0]["blockName"] . "\n";
echo "attrs: " . json_encode($b3[0]["attrs"]) . "\n";
echo "innerBlocks: " . count($b3[0]["innerBlocks"]) . "\n";

// Compare key details with first cover
$pos1 = strpos($raw, "<!-- wp:cover");
$end1 = strpos($raw, "<!-- /wp:cover -->", $pos1);
$sec1 = substr($raw, $pos1, $end1 - $pos1 + 20);
$b1 = parse_blocks($sec1);
echo "\n=== First cover ===\n";
echo "innerHTML len: " . strlen($b1[0]["innerHTML"]) . "\n";

echo "\n=== Third cover ===\n";
echo "innerHTML len: " . strlen($b3[0]["innerHTML"]) . "\n";
echo "innerHTML: " . $b3[0]["innerHTML"] . "\n";
