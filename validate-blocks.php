<?php
require "/var/www/html/wp-load.php";

// Validate blocks using Gutenberg's server-side validation
$content = get_post(60)->post_content;

// Get all blocks with their innerHTML for validation check
$blocks = parse_blocks($content);

function validate_block($block, $depth = 0) {
    $prefix = str_repeat("  ", $depth);
    $name = $block['blockName'] ?? null;
    
    if ($name === null) {
        echo $prefix . "RAW HTML (unparsed block)\n";
        return false;
    }
    
    // Check if the registered block type exists
    $registry = WP_Block_Type_Registry::get_instance();
    $type = $registry->get_registered($name);
    
    if (!$type) {
        echo $prefix . "UNREGISTERED: $name\n";
        return false;
    }
    
    // Check innerHTML for comment/HTML mismatch
    $innerHTML = isset($block['innerHTML']) ? trim($block['innerHTML']) : '';
    
    // Check for known patterns that Gutenberg flags
    // For cover blocks: check span and div structure
    if ($name === 'core/cover') {
        if (preg_match('/<div class="wp-block-cover"><span/', $innerHTML)) {
            // Cover block has span directly after div opening - may cause issues
            // Check if dim class exists
            if (!preg_match('/has-background-dim/', $innerHTML)) {
                echo $prefix . "COVER MISSING dim: $name\n";
                return false;
            }
        }
    }
    
    // For group blocks with grid layout
    if ($name === 'core/group' && isset($block['attrs']['layout']['type']) && $block['attrs']['layout']['type'] === 'grid') {
        // Grid blocks should be dynamic - check innerBlocks count
        if (empty($block['innerBlocks'])) {
            echo $prefix . "GRID EMPTY: $name\n";
            return false;
        }
    }
    
    $valid = true;
    foreach ($block['innerBlocks'] as $ib) {
        if (!validate_block($ib, $depth + 1)) {
            $valid = false;
        }
    }
    
    return $valid;
}

echo "=== Block Validation ===\n";
$all_valid = true;
foreach ($blocks as $i => $b) {
    echo "Block #$i: " . ($b['blockName'] ?? 'RAW') . " - ";
    if (!validate_block($b)) {
        echo "INVALID\n";
        $all_valid = false;
    } else {
        echo "OK\n";
    }
}
echo "\nAll valid: " . ($all_valid ? "YES" : "NO") . "\n";

// Now check block HTML validation more granularly
echo "\n=== Raw block HTML content check ===\n";
$parsed = parse_blocks($content);
$html_content = '';
foreach ($parsed as $b) {
    $html_content .= isset($b['innerHTML']) ? $b['innerHTML'] : '';
    // Add inner content
    if (!empty($b['innerContent'])) {
        foreach ($b['innerContent'] as $ic) {
            if (is_string($ic)) {
                $html_content .= $ic;
            }
        }
    }
}

// Find the "Правильная техника" section's block
echo "\n=== Content around 'Правильная техника' ===\n";
$pos = strpos($content, "Правильная техника");
if ($pos !== false) {
    // Go back to find start of block
    $block_start = strrpos(substr($content, 0, $pos), "<!-- wp:");
    $block_end = strpos($content, "<!-- /wp:", $pos);
    if ($block_end !== false) {
        $block_end = strpos($content, "-->", $block_end) + 3;
    }
    echo substr($content, $block_start, $block_end - $block_start > 0 ? $block_end - $block_start : 500);
}
