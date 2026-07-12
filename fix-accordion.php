<?php
require "/var/www/html/wp-load.php";

$content = get_post(60)->post_content;
$orig = $content;

// Replace accordion-heading: <h3 class="wp-block-accordion-heading">TEXT</h3>
// → <div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-N"><span class="wp-block-accordion-heading__toggle-title">TEXT</span></button></div>
$counter = 0;
$content = preg_replace_callback(
    '/<!-- wp:accordion-heading \{.*?"title":"([^"]+).*?level":(\d+).*?\} -->\s*<h(\d) class="wp-block-accordion-heading">([^<]+)<\/h\d>\s*<!-- \/wp:accordion-heading -->/s',
    function($m) use (&$counter) {
        $counter++;
        // The title comes from the attribute, not the tag content
        // But the tag content should match title attribute
        $title = $m[1]; // from attribute
        $tag_level = $m[3]; // from tag <hX>
        $tag_content = $m[4]; // between tags
        
        // Build correct save HTML
        return '<!-- wp:accordion-heading {"title":"' . $title . '","level":' . $tag_level . '} -->' . "\n" .
               '<div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-' . $counter . '"><span class="wp-block-accordion-heading__toggle-title">' . $tag_content . '</span></button></div>' . "\n" .
               '<!-- /wp:accordion-heading -->';
    },
    $content
);

echo "Replaced: " . $counter . " accordion-heading blocks\n";

// Also fix any remaining accordion items
$content = preg_replace(
    '/<!-- wp:accordion-heading \{.*?"title":"([^"]+).*?level":(\d+).*?\} -->\s*<h(\d) class="wp-block-accordion-heading">([^<]+)<\/h\d>\s*<!-- \/wp:accordion-heading -->/s',
    '',
    $content
);

if ($content !== $orig) {
    $updated = wp_update_post(wp_slash(array(
        'ID' => 60,
        'post_content' => $content
    )));
    if (is_wp_error($updated)) {
        echo "ERROR: " . $updated->get_error_message() . "\n";
    } else {
        echo "OK: Post 60 updated\n";
    }
} else {
    echo "No changes needed\n";
}
