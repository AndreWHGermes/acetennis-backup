<?php
$html = file_get_contents('/var/www/html/output/index.html');

// Split by fullscreen-overlay
$parts = explode('<div class="fullscreen-overlay" id="', $html);
array_shift($parts); // Remove everything before first overlay

$sections = [];
$i = 0;
$all_ids = [];

foreach ($parts as $part) {
    // Extract id
    $id_end = strpos($part, '"');
    $id = substr($part, 0, $id_end);
    $all_ids[] = $id;
    
    // Extract title
    $title_start = strpos($part, 'fullscreen-bar-title">');
    if ($title_start === false) continue;
    $title_start += 23;
    $title_end = strpos($part, '</span>', $title_start);
    $title = trim(html_entity_decode(strip_tags(substr($part, $title_start, $title_end - $title_start))));
    
    // Extract content - from fullscreen-content"> to </div></div>
    $content_start = strpos($part, 'fullscreen-content">');
    if ($content_start === false) continue;
    $content_start += 21;
    
    // Find the matching closing </div></div>
    $depth = 0;
    $content_end = $content_start;
    $len = strlen($part);
    for ($j = $content_start; $j < $len - 6; $j++) {
        $sub = substr($part, $j, 5);
        if ($sub === '<div ') { $depth++; $j += 4; continue; }
        if ($sub === '<div>') { $depth++; $j += 4; continue; }
        if ($sub === '</div>') {
            if ($depth === 0) {
                $content_end = $j + 6;
                break;
            }
            $depth--;
            $j += 5;
            continue;
        }
        if ($sub === '</div' && substr($part, $j+5, 1) === '>') {
            if ($depth === 0) {
                $content_end = $j + 6;
                break;
            }
            $depth--;
            $j += 5;
            continue;
        }
    }
    
    $content = trim(substr($part, $content_start, $content_end - $content_start));
    
    if ($i < 9) $cat = 'main';
    elseif ($i < 11) $cat = 'promo';
    else $cat = 'info';
    
    $sections[] = [
        "id" => $id,
        "title" => $title,
        "category" => $cat,
        "order" => $i,
        "icon" => "file-text",
        "menuLabel" => "",
        "menuDesc" => "",
        "html" => $content,
        "css" => ""
    ];
    $i++;
}

file_put_contents('/var/www/html/data/sections.json', json_encode($sections, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
echo "Found " . count($all_ids) . " overlay blocks\n";
echo "All IDs: " . implode(", ", $all_ids) . "\n";
echo "Wrote " . count($sections) . " sections\n";

// Debug: show html length per section
foreach ($sections as $s) {
    echo "  {$s['id']}: {$s['title']} - " . strlen($s['html']) . " chars\n";
}
