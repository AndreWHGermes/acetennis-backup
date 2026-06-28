<?php
require_once '/var/www/html/wp-load.php';
$c = get_post(151)->post_content;

// 1. Wrap slider section 7 in a Cover block (teal)
$slider7_start = strpos($c, '7. Слайдер gbm-slider');
if ($slider7_start === false) { echo "NF: slider7\n"; exit; }
$hstart = strrpos(substr($c, 0, $slider7_start), '<!-- wp:heading');
$next_sep = strpos($c, '<!-- wp:separator', $hstart + 10);
$section7 = substr($c, $hstart, $next_sep - $hstart);

$cover7 = "\n<!-- wp:cover {\"overlayColor\":\"accent\",\"dimRatio\":20,\"minHeight\":200,\"align\":\"full\",\"tagName\":\"div\"} -->\n"
    .'<div class="wp-block-cover" style="min-height:200px">'
    .'<span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span>'
    .'<div class="wp-block-cover__inner-container">'."\n"
    .'<!-- wp:heading {"level":3,"style":{"color":{"text":"#ffffff"}}} -->'
    .'<h3 class="wp-block-heading" style="color:#ffffff">🎯 Cover + Слайдер gbm-slider</h3>'
    .'<!-- /wp:heading -->'."\n"
    .$section7."\n"
    .'</div></div>'."\n"
    .'<!-- /wp:cover -->'."\n";

$c = substr_replace($c, $cover7, $hstart, $next_sep - $hstart);
echo "Slider 7 wrapped in Cover\n";

// 2. Add labels to existing Cover blocks
$labels = [
    '1. Сетка 2 колонки' => '📦 Cover: Teal — Сетка 2 колонки',
    '2. Сетка 3 колонки' => '📦 Cover: Cyan — Сетка 3 колонки',
    '3. Сетка 4 колонки' => '📦 Cover: Purple — Цифры',
    '4. Сетка 75/25' => '📦 Cover: Orange — Сетка 75/25',
];

foreach ($labels as $search => $label) {
    // Find the heading and add a small label before it
    $pos = strpos($c, $search);
    if ($pos === false) { echo "NF: $search\n"; continue; }
    $hstart2 = strrpos(substr($c, 0, $pos), '<!-- wp:heading');
    $html_start = strpos($c, '>', $hstart2);
    if ($html_start === false) continue;
    
    $label_html = "\n" . '<!-- wp:paragraph {"style":{"typography":{"fontSize":"0.8rem","fontWeight":"600"}},"textColor":"white"} -->'
        . '<p class="has-white-color has-text-color" style="font-size:0.8rem;font-weight:600">' . $label . '</p>'
        . '<!-- /wp:paragraph -->' . "\n";
    
    // Insert label after the heading block close
    $heading_close = strpos($c, '<!-- /wp:heading -->', $hstart2);
    if ($heading_close === false) continue;
    $insert_pos = $heading_close + strlen('<!-- /wp:heading -->');
    
    $c = substr_replace($c, $label_html, $insert_pos, 0);
    echo "Label added: $label\n";
}

$updated = wp_update_post(['ID' => 151, 'post_content' => $c]);
echo "Updated: " . ($updated ? 'YES' : 'NO') . "\n";
echo "Size: " . strlen($c) . "\n";
