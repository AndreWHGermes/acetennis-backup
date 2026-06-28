<?php
require_once '/var/www/html/wp-load.php';
$c = get_post(151)->post_content;

$colors = [
    'vivid-cyan-blue' => 'linear-gradient(135deg,#e0f2fe 0%,#ede9fe 100%)',
    'vivid-purple' => 'linear-gradient(135deg,#ede9fe 0%,#fef3c7 100%)',
    'luminous-vivid-orange' => 'linear-gradient(135deg,#fef3c7 0%,#fce7f3 100%)',
];

foreach ($colors as $col => $grad) {
    $old = '{"overlayColor":"'.$col.'","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"}';
    $new = '{"overlayColor":"'.$col.'","style":{"color":{"gradient":"'.$grad.'"}},"dimRatio":20,"minHeight":200,"align":"full","tagName":"div"}';
    $old_c = '<!-- wp:cover '.$old;
    $new_c = '<!-- wp:cover '.$new;
    $c = str_replace($old_c, $new_c, $c);
    echo "Replaced $col\n";
}

wp_update_post(['ID' => 151, 'post_content' => $c]);
echo "DONE\n";
