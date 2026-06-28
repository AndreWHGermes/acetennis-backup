<?php
require "/var/www/html/wp-load.php";
global $wpdb;
$rows = $wpdb->get_results("SELECT ID, post_title, post_type FROM {$wpdb->posts} WHERE post_content LIKE '%is-style-outline--1%' AND post_status='publish' LIMIT 10");
foreach ($rows as $r) {
    echo "POST: ID={$r->ID}, title={$r->post_title}, type={$r->post_type}\n";
}
