<?php
$html = file_get_contents('/var/www/html/output/index.html');
$sections = [];

// Find all fullscreen-overlay blocks using a more robust approach
$pattern = '/<div class="fullscreen-overlay" id="([^"]+)">.*?<span class="fullscreen-bar-title">(.*?)<\/span>.*?<div class="fullscreen-content">(.*?)<\/div>\s*<\/div>\s*<\/div>/s';

preg_match_all($pattern, $html, $matches, PREG_SET_ORDER);

$i = 0;
foreach ($matches as $m) {
    $id = $m[1];
    $title = trim(html_entity_decode(strip_tags($m[2])));
    $content = trim($m[3]);
    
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
echo "Parsed: " . count($matches) . " matches, wrote " . count($sections) . " sections\n";
echo "IDs: " . implode(", ", array_column($sections, 'id')) . "\n";

// Debug first match
if (count($matches) > 0) {
    echo "First match id: {$matches[0][1]}\n";
    echo "First match title: {$matches[0][2]}\n";
    echo "First match html length: " . strlen($matches[0][3]) . "\n";
}
