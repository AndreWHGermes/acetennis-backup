#!/bin/bash
curl -s -b /tmp/cook3.txt http://localhost/start/admin.php > /tmp/admin_rendered.html
# Extract script content with PHP
php -r '
$h = file_get_contents("/tmp/admin_rendered.html");
if (preg_match("/<script>\s*\n(.+?)<\/script>/s", $h, $m)) {
    $js = $m[1];
    echo "JS length: " . strlen($js) . "\n";
    echo "First 200: " . substr($js, 0, 200) . "\n";
    $pos = strpos($js, "Готово");
    if ($pos !== false) {
        echo "Готово at: $pos\n";
        echo "Context: " . substr($js, max(0,$pos-40), 80) . "\n";
    } else {
        echo "Готово NOT found in script!\n";
    }
    echo "Chars 45-55: |" . substr($js, 45, 10) . "|\n";
} else {
    echo "Script not found!\n";
    echo substr($h, 0, 500);
}
'
