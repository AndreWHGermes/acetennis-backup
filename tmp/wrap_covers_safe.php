<?php
require_once '/var/www/html/wp-load.php';

// 1. Backup
$backup = get_post(111)->post_content;
file_put_contents('/tmp/page111_safe_bak.txt', $backup);
echo "Backup: " . strlen($backup) . " bytes\n";

// 2. Define cover wrappers for each section
$covers = [
    ['search' => '1. Сетка 2 колонки', 'color' => 'accent', 'label' => 'Teal'],
    ['search' => '2. Сетка 3 колонки', 'color' => 'vivid-cyan-blue', 'label' => 'Cyan'],
    ['search' => '3. Сетка 4 колонки', 'color' => 'vivid-purple', 'label' => 'Purple'],
    ['search' => '4. Сетка 2 колонки разной ширины', 'color' => 'luminous-vivid-orange', 'label' => 'Orange'],
    ['search' => '5. Сетка gbm-grid-2-mob', 'color' => 'pale-cyan-blue', 'label' => 'Pale Cyan'],
    ['search' => '6. Карточка сплит', 'color' => 'vivid-green-cyan', 'label' => 'Green'],
    ['search' => '7. Слайдер gbm-slider', 'color' => 'accent', 'label' => 'Teal'],
    ['search' => '8. Слайдер gbm-slider-2', 'color' => 'vivid-cyan-blue', 'label' => 'Cyan'],
    ['search' => '9. Слайдер gbm-slider-3', 'color' => 'vivid-purple', 'label' => 'Purple'],
];

$content = $backup;
$wrapped = 0;

// Process sections in REVERSE order to not break positions
$sections = [];
foreach ($covers as $c) {
    $pos = strpos($content, $c['search']);
    if ($pos === false) { echo "NOT FOUND: {$c['search']}\n"; continue; }
    
    // Find the heading block start
    $heading_start = strrpos(substr($content, 0, $pos), '<!-- wp:heading');
    if ($heading_start === false) { echo "NO HEADING BEFORE: {$c['search']}\n"; continue; }
    
    // Find the end of this section — next heading or end of content
    $search_next = $heading_start + 50;
    $next_heading = strpos($content, '<!-- wp:heading', $search_next + 1);
    $section_end = ($next_heading === false) ? strlen($content) : $next_heading;
    
    $section_content = substr($content, $heading_start, $section_end - $heading_start);
    
    $cover = "\n" . '<!-- wp:cover {"overlayColor":"' . $c['color'] . '","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->' . "\n"
        . '<div class="wp-block-cover" style="min-height:200px">'
        . '<span aria-hidden="true" class="wp-block-cover__background has-' . $c['color'] . '-background-color has-background-dim-20 has-background-dim"></span>'
        . '<div class="wp-block-cover__inner-container">' . "\n"
        . $section_content . "\n"
        . '</div></div>' . "\n"
        . '<!-- /wp:cover -->' . "\n";
    
    $content = substr_replace($content, $cover, $heading_start, $section_end - $heading_start);
    $wrapped++;
    echo "Wrapped: {$c['label']} - {$c['search']}\n";
}

// Update post
$updated = wp_update_post(['ID' => 111, 'post_content' => $content]);
echo "Updated: " . ($updated ? 'YES' : 'NO') . "\n";
echo "Wrapped: $wrapped sections\n";
echo "Size: " . strlen($content) . " bytes\n";
