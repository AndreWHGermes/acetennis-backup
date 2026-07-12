<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

$fixes = [
    'class="wp-block-accordion-item"' => 'class="wp-block-accordion-item" data-wp-interactive="core/accordion-item"',
    'class="wp-block-accordion-heading"' => 'class="wp-block-accordion-heading" data-wp-interactive="core/accordion-heading"',
    'class="wp-block-accordion-panel"' => 'class="wp-block-accordion-panel" data-wp-interactive="core/accordion-panel"',
];

foreach ($fixes as $old => $new) {
    $c = str_replace($old, $new, $c);
}

wp_update_post(wp_slash(["ID" => 60, "post_content" => $c]));
echo "OK\n";
