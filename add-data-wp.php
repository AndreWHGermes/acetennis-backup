<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;
$c = str_replace(
    'class="wp-block-accordion"',
    'class="wp-block-accordion" data-wp-interactive="core/accordion"',
    $c
);
wp_update_post(wp_slash(["ID" => 60, "post_content" => $c]));
echo "OK\n";
