<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

// Reset ALL dim-10 to dim-100 first (safe default)
$c = str_replace("has-background-dim-10", "has-background-dim-100", $c);

// Now add dimRatio:10 only to covers 3+ that want lighter overlay
// But keep dim-100 for covers 0-1 (they match default dimRatio:100)
// And covers 2-10 should have dim-10 BUT with dimRatio:10 explicitly set

// Find all cover blocks
$count = 0;
$c = preg_replace_callback(
    '/<!-- wp:cover ({.*?}) -->/s',
    function($m) use (&$count) {
        $count++;
        $attrs = json_decode($m[1], true);
        if (!$attrs) return $m[0];
        
        // Cover 0 (Место) and Cover 1 (Помогаем): keep dim-100, default dimRatio
        if ($count <= 2) {
            $attrs['dimRatio'] = 100;
            $attrs['isUserOverlayColor'] = true;
        } else {
            // Covers 3+: set dim-10 with dimRatio:10
            $attrs['dimRatio'] = 10;
            $attrs['isUserOverlayColor'] = true;
        }
        return '<!-- wp:cover ' . json_encode($attrs, JSON_UNESCAPED_SLASHES) . ' -->';
    },
    $c
);

echo "Covers processed: $count\n";

// Now fix the HTML to match: covers 3+ need dim-10
$c = preg_replace_callback(
    '/<!-- wp:cover ({.*?}) -->.*?<span[^>]*class="[^"]*has-background-dim-(\d+)[^"]*"/s',
    function($m) {
        $attrs = json_decode($m[1], true);
        $target_dim = $attrs['dimRatio'] ?? 100;
        $current_dim = $m[2];
        if ($current_dim != $target_dim) {
            // Replace the dim class
            return str_replace(
                "has-background-dim-$current_dim",
                "has-background-dim-$target_dim",
                $m[0]
            );
        }
        return $m[0];
    },
    $c
);

$result = wp_update_post(wp_slash(['ID' => 60, 'post_content' => $c]));
echo is_wp_error($result) ? "ERR" : "OK";
echo "\n";

// Verify
$v = get_post(60)->post_content;
preg_match_all('/<!-- wp:cover ({.*?}) -->/s', $v, $vm);
foreach ($vm[1] as $i => $attrs_json) {
    $a = json_decode($attrs_json, true);
    $dim_html = preg_match('/has-background-dim-(\d+)/', substr($v, strpos($v, $vm[0][$i])), $dm) ? $dm[1] : '?';
    echo "Cover $i: attr dimRatio=" . ($a['dimRatio'] ?? '?') . " HTML dim=$dim_html " . (($a['dimRatio'] ?? '?') == $dim_html ? "✓" : "✗") . "\n";
}
