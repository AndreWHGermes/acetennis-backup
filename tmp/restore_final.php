<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;

// Get 4th latest revision (before Cover color edits)
$rev = $wpdb->get_var("SELECT ID FROM wp_posts WHERE post_type='revision' AND post_parent=111 ORDER BY ID DESC LIMIT 1 OFFSET 3");
if (!$rev) { echo "NO_REVISION\n"; exit; }
echo "REV_ID=$rev\n";

$content = get_post($rev)->post_content;
echo "LEN=" . strlen($content) . "\n";

if (strlen($content) > 5000) {
    wp_update_post(['ID' => 111, 'post_content' => $content]);
    echo "RESTORED\n";
} else {
    echo "TOO_SHORT\n";
}
