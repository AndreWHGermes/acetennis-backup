<?php
$html = file_get_contents('/var/www/html/output/index.html');

// Split by fullscreen-overlay
$parts = explode('<div class="fullscreen-overlay" id="', $html);
array_shift($parts);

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
    $title_start += strlen('fullscreen-bar-title">');
    $title_end = strpos($part, '</span>', $title_start);
    $title = trim(html_entity_decode(strip_tags(substr($part, $title_start, $title_end - $title_start))));
    
    // Find content start
    $content_start = strpos($part, 'fullscreen-content">');
    if ($content_start === false) continue;
    $content_start += strlen('fullscreen-content">');
    
    // Count div depth from content_start to find matching </div></div>
    $depth = 1; // We're inside the content div
    $content_end = $content_start;
    $len = strlen($part);
    
    for ($j = $content_start; $j < $len - 6; $j++) {
        $ch = $part[$j];
        
        if ($ch === '<') {
            $tag_end = strpos($part, '>', $j);
            if ($tag_end === false) continue;
            $tag = substr($part, $j + 1, $tag_end - $j - 1);
            
            // Check if it's a closing tag
            if ($tag[0] === '/') {
                $tag_name = substr($tag, 1);
                // Remove attributes if any
                $space = strpos($tag_name, ' ');
                if ($space !== false) $tag_name = substr($tag_name, 0, $space);
                
                if ($tag_name === 'div') {
                    $depth--;
                    if ($depth === 0) {
                        // Found the closing </div> of our content div
                        $content_end = $j;
                        // Now skip the </div> for the overlay div too
                        // Actually our </div> IS the content closing
                        // The next </div> closes the overlay
                        break;
                    }
                    $j = $tag_end;
                    continue;
                }
            } else {
                // Opening tag
                $tag_name = $tag;
                $space = strpos($tag_name, ' ');
                if ($space !== false) $tag_name = substr($tag_name, 0, $space);
                $space = strpos($tag_name, "\n");
                if ($space !== false) $tag_name = substr($tag_name, 0, $space);
                
                // Self-closing tags don't affect depth
                $self_closing = ['br', 'hr', 'img', 'input', 'meta', 'link', 'area', 'base', 'col', 'embed', 'source', 'track', 'wbr'];
                if (!in_array($tag_name, $self_closing) && $tag[$tag_end - 1] !== '/') {
                    $depth++;
                }
                $j = $tag_end;
                continue;
            }
            $j = $tag_end;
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

foreach ($sections as $s) {
    echo "  {$s['id']}: {$s['title']} - " . strlen($s['html']) . " chars\n";
}
