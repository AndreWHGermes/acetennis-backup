<?php
require "/var/www/html/wp-load.php";

// Render a brand new cover block via do_blocks() to see what save produces
$sample = <<<HTML
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-100 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:paragraph -->
<p>Test content inside cover</p>
<!-- /wp:paragraph -->
</div></div>
<!-- /wp:cover -->
HTML;

echo "=== INPUT (same format as post 60) ===\n";
echo $sample . "\n\n";

$rendered = do_blocks($sample);
echo "=== RENDERED OUTPUT ===\n";
echo $rendered . "\n";

// Now compare - is the rendered output structurally different?
echo "\n=== What does the block validator think? ===\n";
$blocks = parse_blocks($sample);
echo "Block name: " . ($blocks[0]['blockName'] ?? 'null') . "\n";
echo "Attributes: " . json_encode($blocks[0]['attrs']) . "\n";
echo "innerHTML len: " . strlen($blocks[0]['innerHTML'] ?? '') . "\n";

// Now test with a cover that has dim-10
$sample2 = <<<HTML
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:paragraph -->
<p>Test dim-10</p>
<!-- /wp:paragraph -->
</div></div>
<!-- /wp:cover -->
HTML;

echo "\n\n=== DIM-10 TEST ===\n";
$blocks2 = parse_blocks($sample2);
echo "Block name: " . ($blocks2[0]['blockName'] ?? 'null') . "\n";
echo "Attributes: " . json_encode($blocks2[0]['attrs']) . "\n";

// The key validation is in JS, but render should match
// Let's try with the EXACT format Gutenberg save() uses
echo "\n\n=== Fresh cover via WP render ===\n";
$fresh = <<<HTML
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-100 has-background-dim"></span><div class="wp-block-cover__inner-container"></div></div>
<!-- /wp:cover -->
HTML;
echo "Fresh cover innerHTML: " . json_encode(parse_blocks($fresh)[0]['innerHTML']) . "\n";
