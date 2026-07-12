<?php
require "/var/www/html/wp-load.php";

$raw = get_post(60)->post_content;

// Step 1: Replace the problematic Правильная техника cover with one
// that is an EXACT copy of the first cover (Место) structure but with different text

// Find the 3rd cover (index 2, 0-based)
$pos = 0;
for ($i = 0; $i < 3; $i++) {
    $pos = strpos($raw, "<!-- wp:cover", $pos);
    if ($pos === false) break;
    if ($i < 2) $pos++;
}
$cover_end = strpos($raw, "<!-- /wp:cover -->", $pos) + 20;

// The old section
$old = substr($raw, $pos, $cover_end - $pos);

// Build new section - exactly like working covers but Правильная техника content
// Using the EXACT same HTML format as the first working cover
$new = <<<'COVER'
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-100 has-background-dim"></span><div class="wp-block-cover__inner-container"><!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px"><!-- wp:heading -->
<h2 class="wp-block-heading">Правильная техника — основа успеха</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>При этом мы уделяем большое внимание не только атмосфере и развитию личности, но и спортивной базе. Правильная техника формируется с первых занятий.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Поэтому значительная часть тренировочного процесса посвящена постановке техники теннисных ударов детям, работе ног, координации движений и формированию правильных игровых привычек.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Если вы ищете школу тенниса для детей в Санкт‑Петербурге, где ребёнка развивают комплексно, вы находитесь в правильном месте.</p>
<!-- /wp:paragraph -->

<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons"><!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Записать ребёнка на теннис</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons --></div>
<!-- /wp:group --></div></div>
<!-- /wp:cover -->
COVER;

// Replace in content
$new_raw = substr_replace($raw, $new, $pos, strlen($old));

// Verify
echo "Old len: " . strlen($old) . " New len: " . strlen($new) . "\n";

// Compare with original
$old_first = strpos($raw, "<!-- wp:cover");
$old_first_end = strpos($raw, "<!-- /wp:cover -->", $old_first) + 20;
$first = substr($raw, $old_first, $old_first_end - $old_first);

echo "\n=== First cover ===\n";
echo $first . "\n\n";

echo "\n=== New third cover ===\n";
echo $new . "\n\n";

// Check they have same innerHTML length
$b1 = parse_blocks($first);
$b3 = parse_blocks($new);
echo "First innerHTML len: " . strlen($b1[0]["innerHTML"]) . "\n";
echo "Third innerHTML len: " . strlen($b3[0]["innerHTML"]) . "\n";
echo "Match: " . (strlen($b1[0]["innerHTML"]) === strlen($b3[0]["innerHTML"]) ? "YES" : "NO") . "\n";

// Save
$result = wp_update_post(wp_slash(array(
    'ID' => 60,
    'post_content' => $new_raw
)));
if (is_wp_error($result)) {
    echo "ERROR: " . $result->get_error_message() . "\n";
} else {
    echo "\nOK: Post 60 updated\n";
}
