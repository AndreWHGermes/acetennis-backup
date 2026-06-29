<?php
// Read modified content
$content = file_get_contents("/tmp/post_159_final.html");
echo "Content length: " . strlen($content) . "\n";

// Escape single quotes for shell
$escaped = escapeshellarg($content);
$cmd = "wp --allow-root post update 159 --post_content=" . $escaped;
$output = shell_exec($cmd);
echo "WP-CLI output: " . $output . "\n";
echo "DONE\n";
