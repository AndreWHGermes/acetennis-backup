<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;
$table = $wpdb->prefix . 'gblocks_block_modes';

// Check if mode already exists
$exists = $wpdb->get_var($wpdb->prepare(
    "SELECT COUNT(*) FROM $table WHERE option_class = %s",
    'gbm-slider-free'
));

if ($exists > 0) {
    echo "EXISTS_ALREADY\n";
    exit;
}

// Get max sort_order
$max_sort = (int) $wpdb->get_var("SELECT MAX(sort_order) FROM $table");

// Insert for core/group
$wpdb->insert($table, [
    'block_name'    => 'core/group',
    'control_label' => 'Режим блока',
    'option_label'  => 'Free-слайдер',
    'option_class'  => 'gbm-slider-free',
    'sort_order'    => $max_sort + 1,
    'is_active'     => 1,
]);

$id = $wpdb->insert_id;
echo "INSERTED core/group ID=$id\n";

// Also for core/group-grid
$max_sort = (int) $wpdb->get_var("SELECT MAX(sort_order) FROM $table");
$wpdb->insert($table, [
    'block_name'    => 'core/group-grid',
    'control_label' => 'Режим сетки',
    'option_label'  => 'Free-слайдер',
    'option_class'  => 'gbm-slider-free',
    'sort_order'    => $max_sort + 1,
    'is_active'     => 1,
]);

$id2 = $wpdb->insert_id;
echo "INSERTED core/group-grid ID=$id2\n";

// For core/gallery
$max_sort = (int) $wpdb->get_var("SELECT MAX(sort_order) FROM $table");
$wpdb->insert($table, [
    'block_name'    => 'core/gallery',
    'control_label' => 'Режим галереи',
    'option_label'  => 'Free-слайдер',
    'option_class'  => 'gbm-slider-free',
    'sort_order'    => $max_sort + 1,
    'is_active'     => 1,
]);

$id3 = $wpdb->insert_id;
echo "INSERTED core/gallery ID=$id3\n";

echo "DONE\n";
