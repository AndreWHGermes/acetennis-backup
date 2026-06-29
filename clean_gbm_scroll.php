<?php
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$content = file_get_contents($path);
$lines = explode("\n", $content);

// Find where Python garbage starts: "with open("
$clean_end = 0;
foreach ($lines as $i => $line) {
    if (strpos($line, "with open(") !== false) {
        $clean_end = $i;
        break;
    }
}

if ($clean_end > 0) {
    // Keep everything before the Python garbage
    // The line $clean_end-1 might need its original closing brace restored
    $last_clean_line = $lines[$clean_end - 1];
    // Check if the line at $clean_end contains something like "}with open("
    // If so, add the closing } if not present
    $result = implode("\n", array_slice($lines, 0, $clean_end));
    
    // Add our mobile CSS fix at the end
    $result .= "\n\n/* Равная высота скролл-блоков на мобильном */\n";
    $result .= "@media (max-width: 781px) {\n";
    $result .= "    .gbm-scroll,\n";
    $result .= "    .gbm-scroll-sm {\n";
    $result .= "        align-items: stretch;\n";
    $result .= "    }\n";
    $result .= "    .gbm-scroll > *,\n";
    $result .= "    .gbm-scroll-sm > * {\n";
    $result .= "        height: 100%;\n";
    $result .= "        display: flex;\n";
    $result .= "        flex-direction: column;\n";
    $result .= "    }\n";
    $result .= "    .gbm-scroll .wp-block-cover,\n";
    $result .= "    .gbm-scroll-sm .wp-block-cover {\n";
    $result .= "        min-height: 100% !important;\n";
    $result .= "    }\n";
    $result .= "}\n";
    
    file_put_contents($path, $result);
    echo "Fixed! Lines: " . count(explode("\n", $result)) . "\n";
} else {
    echo "No Python garbage found. Current lines: " . count($lines) . "\n";
}
