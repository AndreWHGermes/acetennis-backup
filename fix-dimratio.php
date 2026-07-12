<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

// Remove the dim-100 I just set (reset back to original)
$c = str_replace("has-background-dim-100", "has-background-dim-10", $c);

// Now fix: add dimRatio:10 attribute to cover blocks 3+
$count = 0;
$c = preg_replace_callback(
    '/<!-- wp:cover ({.*?}) -->/s',
    function($m) use (&$count) {
        $count++;
        if ($count <= 2) return $m[0]; // keep first two covers as-is
        
        $attrs = json_decode($m[1], true);
        if ($attrs && !isset($attrs['dimRatio'])) {
            $attrs['dimRatio'] = 10;
        }
        return '<!-- wp:cover ' . json_encode($attrs, JSON_UNESCAPED_SLASHES) . ' -->';
    },
    $c
);

echo "Covers processed: $count\n";

// Save
$result = wp_update_post(wp_slash(['ID' => 60, 'post_content' => $c]));
echo is_wp_error($result) ? "ERR: " . $result->get_error_message() : "OK";
echo "\n";
