<?php
/**
 * TEMPLATE: Create a Gutenberg-valid page programmatically
 *
 * Read docs/programmatic-page-creation.md for the full guide.
 * Copy this file, fill in your content, run via:
 *   cat your-file.php | ssh host "docker exec -i wp-demo sh -c 'cat > /tmp/script.php'"
 *   ssh host "docker exec wp-demo php /tmp/script.php"
 */

// ==================== HELPER FUNCTIONS ====================

function _esc($s) { return htmlspecialchars($s, ENT_QUOTES | ENT_HTML5, 'UTF-8'); }

function blk($name, $attrs = [], $html = '') {
    $json = $attrs ? ' ' . json_encode($attrs, JSON_UNESCAPED_UNICODE) : '';
    // CRITICAL: space BEFORE --> is REQUIRED by Gutenberg parser
    return "<!-- wp:{$name}{$json} -->{$html}<!-- /wp:{$name} -->\n";
}

function g($attrs, $inner) {
    $classes = 'wp-block-group';
    if (!empty($attrs['className'])) $classes .= ' ' . $attrs['className'];
    $json = json_encode($attrs, JSON_UNESCAPED_UNICODE);
    return "<!-- wp:group {$json} -->\n<div class=\"{$classes}\">{$inner}</div>\n<!-- /wp:group -->\n";
}

function h($text, $level = 2, $className = '') {
    $a = $level !== 2 ? ['level' => $level] : [];
    if ($className) $a['className'] = $className;
    $cls = 'wp-block-heading' . ($className ? " {$className}" : '');
    $t = _esc($text);
    return blk('heading', $a, "<h{$level} class=\"{$cls}\">{$t}</h{$level}>");
}

function p($text, $className = '') {
    $a = $className ? ['className' => $className] : [];
    $cls = $className ? " class=\"{$className}\"" : '';
    return blk('paragraph', $a, "<p{$cls}>" . _esc($text) . "</p>");
}

function ul($items) {
    $lis = '';
    foreach ($items as $i) $lis .= "<li>" . _esc($i) . "</li>";
    return blk('list', [], "<ul class=\"wp-block-list\">{$lis}</ul>");
}

function btn($text) {
    $t = _esc($text);
    return "<!-- wp:buttons {\"layout\":{\"type\":\"flex\",\"justifyContent\":\"center\"}} -->\n"
        . "<div class=\"wp-block-buttons\"><!-- wp:button -->"
        . "<div class=\"wp-block-button\"><a class=\"wp-block-button__link wp-element-button\" href=\"#\">{$t}</a></div>"
        . "<!-- /wp:button --></div>\n<!-- /wp:buttons -->\n";
}

// ==================== CONTENT CONSTRUCTION ====================

$content = '';

// --- Add your sections here ---
// Example: a grid with cards
$content .= g(['layout' => ['type' => 'grid', 'columnCount' => 3]],
    g(['className' => 'card'], h("Card 1", 3) . p("Content for card 1.")) .
    g(['className' => 'card'], h("Card 2", 3) . p("Content for card 2.")) .
    g(['className' => 'card'], h("Card 3", 3) . p("Content for card 3."))
);

// ==================== CREATE PAGE ====================

require_once '/var/www/html/wp-load.php';

// Do NOT use wp_slash() — wp_insert_post handles it
$post_id = wp_insert_post([
    'post_title'   => 'Page Title',
    'post_name'    => 'page-slug',
    'post_content' => $content,
    'post_status'  => 'publish',
    'post_type'    => 'page',
    'post_author'  => 1,
]);

if (is_wp_error($post_id)) {
    echo "ERROR: " . $post_id->get_error_message() . "\n";
    exit(1);
}

echo "Page created! ID: {$post_id}\n";
echo "URL: " . get_permalink($post_id) . "\n";
echo "Content: " . strlen($content) . " chars\n";

// Verify blocks parsed correctly
$saved = get_post($post_id);
$blocks = parse_blocks($saved->post_content);
$named = 0; $free = 0;
foreach ($blocks as $b) {
    if ($b['blockName']) $named++; else $free++;
}
echo "Blocks: {$named} named, {$free} freeform\n";
