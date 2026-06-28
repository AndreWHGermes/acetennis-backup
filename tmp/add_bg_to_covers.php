<?php
require_once '/var/www/html/wp-load.php';
$c = get_post(151)->post_content;

$gradients = [
    'accent' => 'linear-gradient(135deg,#ccfbf1 0%,#e0f2fe 100%)',
    'vivid-cyan-blue' => 'linear-gradient(135deg,#e0f2fe 0%,#ede9fe 100%)',
    'vivid-purple' => 'linear-gradient(135deg,#ede9fe 0%,#fef3c7 100%)',
    'luminous-vivid-orange' => 'linear-gradient(135deg,#fef3c7 0%,#fce7f3 100%)',
    'accent-second' => 'linear-gradient(135deg,#ccfbf1 0%,#f0fdf4 100%)',
];

// For each cover, add a background gradient
foreach ($gradients as $key => $grad) {
    $search = '<!-- wp:cover {';
    $pos = strpos($c, $search, $key === 'accent-second' ? strpos($c, 'accent', 500) : 0);
    if ($pos === false && $key === 'accent-second') {
        // Find second occurrence of accent
        $first = strpos($c, $search);
        $pos = strpos($c, $search, $first + 100);
    }
    if ($pos === false) continue;
    
    $close = strpos($c, '}', $pos);
    if ($close === false) continue;
    
    $attr_json = substr($c, $pos + strlen($search) - 1, $close - $pos - strlen($search) + 1);
    $attrs = json_decode($attr_json, true);
    if (!$attrs) continue;
    
    $attrs['style'] = ['color' => ['gradient' => $grad]];
    $new_json = json_encode($attrs, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    
    $old = substr($c, $pos, $close - $pos + 1);
    $new = '<!-- wp:cover ' . $new_json;
    $c = str_replace($old, $new, $c);
    
    echo "Added background to $key\n";
}

wp_update_post(['ID' => 151, 'post_content' => $c]);
echo "DONE\n";
