<?php
require "/var/www/html/wp-load.php";

// Compare fresh accordion-item vs stored
$fresh = <<<HTML
<!-- wp:accordion-item -->
<div class="wp-block-accordion-item">
<!-- wp:accordion-heading {"title":"Test","level":3} -->
<div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-test"><span class="wp-block-accordion-heading__toggle-title">Test</span></button></div>
<!-- /wp:accordion-heading -->
<!-- wp:accordion-panel -->
<div class="wp-block-accordion-panel">
<!-- wp:paragraph -->
<p>Test answer</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:accordion-panel -->
</div>
<!-- /wp:accordion-item -->
HTML;
$fb = parse_blocks($fresh);
foreach ($fb[0]["innerBlocks"] as $i => $ib) {
    echo "Fresh [$i] " . $ib["blockName"] . " innerHTML:\n" . json_encode($ib["innerHTML"]) . "\n\n";
}

echo "---\n\n";

$c = get_post(60)->post_content;
preg_match("/<!-- wp:accordion.*?<!-- \/wp:accordion -->/s", $c, $m);
$stored = parse_blocks($m[0]);
$first_item = $stored[0]["innerBlocks"][0];
foreach ($first_item["innerBlocks"] as $i => $ib) {
    echo "Stored [$i] " . $ib["blockName"] . " innerHTML:\n" . json_encode($ib["innerHTML"]) . "\n\n";
}

// Compare heading HTML char by char
$fh = $fb[0]["innerBlocks"][0]["innerHTML"];
$sh = $first_item["innerBlocks"][0]["innerHTML"];
echo "Heading match: " . ($fh === $sh ? "YES" : "NO") . "\n";
if ($fh !== $sh) {
    echo "Fresh len: " . strlen($fh) . " Stored len: " . strlen($sh) . "\n";
    for ($i = 0; $i < min(strlen($fh), strlen($sh)); $i++) {
        if ($fh[$i] !== $sh[$i]) {
            echo "Diff at $i: fresh='" . $fh[$i] . "' stored='" . $sh[$i] . "'\n";
            echo "Context fresh: " . json_encode(substr($fh, max(0,$i-10), 30)) . "\n";
            echo "Context stored: " . json_encode(substr($sh, max(0,$i-10), 30)) . "\n";
            break;
        }
    }
}

// Compare panel HTML
$fp = $fb[0]["innerBlocks"][1]["innerHTML"];
$sp = $first_item["innerBlocks"][1]["innerHTML"];
echo "\nPanel match: " . ($fp === $sp ? "YES" : "NO") . "\n";
if ($fp !== $sp) {
    echo "Fresh len: " . strlen($fp) . " Stored len: " . strlen($sp) . "\n";
    for ($i = 0; $i < min(strlen($fp), strlen($sp)); $i++) {
        if ($fp[$i] !== $sp[$i]) {
            echo "Diff at $i: fresh='" . $fp[$i] . "' stored='" . $sp[$i] . "'\n";
            echo "Context fresh: " . json_encode(substr($fp, max(0,$i-10), 20)) . "\n";
            echo "Context stored: " . json_encode(substr($sp, max(0,$i-10), 20)) . "\n";
            break;
        }
    }
}
