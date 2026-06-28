<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;

// Get the third latest revision (before our changes)
$revision_id = $wpdb->get_var($wpdb->prepare(
    "SELECT ID FROM $wpdb->posts WHERE post_type = 'revision' AND post_parent = %d ORDER BY post_date DESC LIMIT 1 OFFSET 2",
    111
));

echo "Revision ID: " . ($revision_id ?: 'not found') . "\n";

if ($revision_id) {
    $revision = get_post($revision_id);
    $content = $revision->post_content;
    echo "Content length: " . strlen($content) . "\n";
    
    if (strlen($content) > 1000) {
        $updated = wp_update_post(['ID' => 111, 'post_content' => $content]);
        echo "Restored: " . ($updated ? 'YES' : 'NO') . "\n";
    } else {
        echo "Content too short, skipping\n";
    }
}
