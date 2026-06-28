<?php
require_once '/var/www/html/wp-load.php';

$post = get_post(111);
$content = $post->post_content;

// Colors for covers
$covers = [
    ['slug' => 'accent', 'label' => 'Teal'],
    ['slug' => 'vivid-cyan-blue', 'label' => 'Cyan'],
    ['slug' => 'vivid-purple', 'label' => 'Purple'],
];

// Find each slider section heading and wrap in cover
// Pattern: heading + group slider = one cover block
$ci = 0;
$patterns = [
    '/<!-- wp:heading -->\s*<h2[^>]*>7\. Слайдер.*?<!-- \/wp:group -->\s*<!-- wp:separator/s',
    '/<!-- wp:heading -->\s*<h2[^>]*>8\. Слайдер.*?<!-- \/wp:group -->\s*<!-- wp:separator/s',
    '/<!-- wp:heading -->\s*<h2[^>]*>9\. Слайдер.*?<!-- \/wp:group -->\s*<!-- wp:separator/s',
];

foreach ($patterns as $pattern) {
    if (preg_match($pattern, $content, $matches)) {
        $block = $matches[0];
        $c = $covers[$ci % count($covers)];
        
        $wrapper_start = '<!-- wp:cover {"overlayColor":"'.$c['slug'].'","dimRatio":20,"minHeight":300,"align":"full","tagName":"div"} -->' .
            "\n" . '<div class="wp-block-cover" style="min-height:300px">' .
            '<span aria-hidden="true" class="wp-block-cover__background has-'.$c['slug'].'-background-color has-background-dim-20 has-background-dim"></span>' .
            '<div class="wp-block-cover__inner-container">' . "\n";
        
        $wrapper_end = "\n" . '</div></div>' . "\n" . '<!-- /wp:cover -->' . "\n";
        
        $wrapped = $wrapper_start . $block . $wrapper_end;
        $content = str_replace($block, $wrapped, $content);
        echo "Wrapped slider " . (7 + $ci) . " with {$c['label']}\n";
        $ci++;
    }
}

if ($ci === 0) {
    echo "No patterns matched. Checking content...\n";
    if (strpos($content, '7. Слайдер') !== false) echo "Found '7. Слайдер'\n";
    if (strpos($content, 'gbm-slider') !== false) echo "Found gbm-slider\n";
}

$updated = wp_update_post(['ID' => 111, 'post_content' => $content]);
echo "Updated: " . ($updated ? 'YES' : 'NO') . "\n";
echo "Wrapped: $ci covers\n";
