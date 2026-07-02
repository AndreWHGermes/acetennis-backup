<?php
$html = file_get_contents('/var/www/html/output/index.html');
$sections = [];

// Match single-line fullscreen-overlay blocks
preg_match_all('/<div class="fullscreen-overlay" id="([^"]+)"><div class="fullscreen-bar">.*?<span class="fullscreen-bar-title">(.*?)<\/span>.*?<div class="fullscreen-content">(.*?)<\/div><\/div><\/div>/s', $html, $matches, PREG_SET_ORDER);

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
echo "Extracted " . count($sections) . " sections\n";
