<?php
/**
 * create-gutenberg-page.php — Reusable template
 * 
 * Creates a WordPress page from a local HTML file containing Gutenberg block markup.
 * Use this when wp-cli shell escaping breaks on large content (>5KB) with
 * special characters like <!--, -->, &quot;, $, etc.
 *
 * Usage:
 *   1. Place your Gutenberg HTML in /tmp/page_content.html inside the container
 *   2. Run: cat create-gutenberg-page.php | docker exec -i wp-demo php
 *   3. Or pipe via SSH: cat create-gutenberg-page.php | ssh host 'docker exec -i wp-demo php'
 *
 * Tested with 189KB Gutenberg content (Cover, Columns, gblocks/card, SVG, Gallery, Accordion)
 */

require_once '/var/www/html/wp-load.php';

$file_path = '/tmp/page_content.html';
$content = file_get_contents($file_path);

if (!$content) {
    die("Failed to read content file: $file_path\n");
}

$args = array(
    'post_title'   => 'Новая страница',
    'post_content' => $content,
    'post_status'  => 'publish',
    'post_type'    => 'page',
);

$post_id = wp_insert_post($args);

if (is_wp_error($post_id)) {
    die("Error: " . $post_id->get_error_message() . "\n");
}

echo "OK: Page created ID $post_id\n";
echo "Title: " . get_the_title($post_id) . "\n";
echo "Content length: " . strlen($content) . " chars\n";
echo "URL: " . get_permalink($post_id) . "\n";
