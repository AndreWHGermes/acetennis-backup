<?php
require "/var/www/html/wp-load.php";

// The issue: blocks after "помогаем развивать" cover are flagged by Gutenberg
// Let's look at the EXACT HTML structure that Gutenberg sees and compare with save()

// Get the full block structure with innerHTML
$content = get_post(60)->post_content;
$blocks = parse_blocks($content);

echo "=== Full block tree with innerHTML first 100 chars ===\n";
foreach ($blocks as $i => $b) {
    $name = $b['blockName'] ?? 'RAW';
    $attrs = !empty($b['attrs']) ? json_encode($b['attrs']) : '';
    $html = isset($b['innerHTML']) ? trim(substr($b['innerHTML'], 0, 120)) : '';
    echo "#$i: $name $attrs\n";
    echo "  HTML: " . str_replace("\n", "\\n", $html) . "\n";
    
    if (!empty($b['innerBlocks'])) {
        foreach ($b['innerBlocks'] as $j => $ib) {
            $iname = $ib['blockName'] ?? 'RAW';
            $iattrs = !empty($ib['attrs']) ? json_encode($ib['attrs']) : '';
            echo "  [$j] $iname $iattrs\n";
        }
    }
}

// Now check: is the issue that group blocks use "card" class
// but gbm-template/card block is registered?
// The content has: <!-- wp:group {"className":"card"} -->
// But gbm-template/card is a different block type
echo "\n\n=== Card blocks check ===\n";
// Count group blocks with className card
$card_count = preg_match_all('/<!-- wp:group \{"className":"card"\} -->/', $content);
echo "Group blocks with className='card': $card_count\n";

// Check if there are any <!-- wp:gbm-template/card --> blocks
$gbm_card = preg_match_all('/<!-- wp:gbm-template\/card/', $content);
echo "gbm-template/card blocks: $gbm_card\n";

// The original content uses group with card className, NOT gbm-template/card
// This is fine as long as the block type is 'core/group'

// Check for the specific HTML pattern Gutenberg might reject
echo "\n\n=== Checking HTML wrapper mismatch ===\n";
// core/group with className=card - what does save() expect?
// Just a div with class wp-block-group card

// Check the first cover block's HTML details
echo "\n=== Cover block innerHTML detailed ===\n";
foreach ($blocks as $i => $b) {
    if ($b['blockName'] === 'core/cover') {
        $html = $b['innerHTML'] ?? '';
        // Count spans
        $spans = substr_count($html, '<span');
        $divs = substr_count($html, '<div');
        echo "Cover #$i: spans=$spans divs=$divs len=" . strlen($html) . "\n";
        
        // Check if there's a .wp-block-cover__inner-container div
        if (strpos($html, 'wp-block-cover__inner-container') === false) {
            echo "  WARNING: missing __inner-container!\n";
        }
        if (strpos($html, 'wp-block-cover__background') === false) {
            echo "  WARNING: missing __background span!\n";
        }
        
        // Check for dim class
        if (preg_match('/has-background-dim-\d+/', $html, $dm)) {
            echo "  dim: {$dm[0]}\n";
        }
    }
}
