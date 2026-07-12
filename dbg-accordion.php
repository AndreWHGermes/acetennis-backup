<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;
preg_match("/<!-- wp:accordion.*?<!-- \/wp:accordion -->/s", $c, $m);
$b = parse_blocks($m[0]);
$acc = $b[0];
foreach ($acc["innerBlocks"] as $i => $item) {
    echo "Item $i: " . $item["blockName"] . "\n";
    echo "  innerHTML: " . json_encode(substr($item["innerHTML"],0,100)) . "\n";
    $ib_blocks = $item["innerBlocks"] ?? [];
    echo "  innerBlocks: " . count($ib_blocks) . "\n";
    foreach ($ib_blocks as $j => $ib) {
        echo "  [$j] " . $ib["blockName"] . "\n";
        $html = substr($ib["innerHTML"] ?? "", 0, 150);
        echo "    innerHTML: " . json_encode($html) . "\n";
        if (!empty($ib["innerBlocks"])) {
            foreach ($ib["innerBlocks"] as $k => $iib) {
                echo "    [$k] " . $iib["blockName"] . "\n";
            }
        }
    }
}
