<?php
require "/var/www/html/wp-load.php";

// Create a pristine post with one accordion block
$test = <<<HTML
<!-- wp:accordion {"autoclose":true} -->
<div class="wp-block-accordion">
<!-- wp:accordion-item -->
<div class="wp-block-accordion-item">
<!-- wp:accordion-heading {"title":"Test","level":3} -->
<div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-t"><span class="wp-block-accordion-heading__toggle-title">Test</span></button></div>
<!-- /wp:accordion-heading -->
<!-- wp:accordion-panel -->
<div class="wp-block-accordion-panel">
<!-- wp:paragraph -->
<p>Answer</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:accordion-panel -->
</div>
<!-- /wp:accordion-item -->
</div>
<!-- /wp:accordion -->
HTML;

$id = wp_insert_post(wp_slash([
    "post_title" => "ACCORDION TEST",
    "post_content" => $test,
    "post_status" => "publish",
    "post_type" => "page",
    "post_author" => 1
]));

echo "ID: $id\n";

// Read it back
$saved = get_post($id)->post_content;
echo "=== SAVED ===\n";
echo $saved . "\n";
echo "=== END ===\n";

$blocks = parse_blocks($saved);
$acc = $blocks[0];
echo "\ninnerHTML: " . json_encode($acc["innerHTML"]) . "\n";
echo "has is-layout-flow: " . (strpos($acc["innerHTML"], "is-layout-flow") !== false ? "YES\n" : "NO\n");
echo "has data-wp: " . (strpos($acc["innerHTML"], "data-wp") !== false ? "YES\n" : "NO\n");

// Clean up
wp_delete_post($id, true);
echo "Cleaned up.\n";
