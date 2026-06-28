<?php
require "/var/www/html/wp-load.php";
global $wpdb;
$rows = $wpdb->get_results("SELECT option_name, option_value FROM {$wpdb->options} WHERE option_value LIKE '%is-style-outline--1%' LIMIT 5");
foreach ($rows as $r) {
    echo "OPTION: " . $r->option_name . "\n";
    echo substr($r->option_value, 0, 500) . "\n---\n";
}
