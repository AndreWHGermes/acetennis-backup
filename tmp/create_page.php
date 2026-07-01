<?php
require_once '/var/www/html/wp-load.php';
$content = file_get_contents('/tmp/page_content_1111.html');
if (!$content) {
    die("Failed to read content file\n");
}
$args = array(
    'post_title'    => 'Тестовая страница',
    'post_content'  => $content,
    'post_status'   => 'publish',
    'post_type'     => 'page',
);
$post_id = wp_insert_post($args);
if (is_wp_error($post_id)) {
    die("Error: " . $post_id->get_error_message() . "\n");
}
echo "Page created: ID $post_id\n";
echo "Title: Тестовая страница\n";
echo "Content length: " . strlen($content) . " chars\n";
