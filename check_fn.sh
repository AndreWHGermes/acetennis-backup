#!/bin/bash
curl -s -b /tmp/cook3.txt http://localhost/start/admin.php > /tmp/admin_rendered.html
php -r '
$h = file_get_contents("/tmp/admin_rendered.html");
if (preg_match("/<script>\s*\n(.+?)<\/script>/s", $h, $m)) {
    $js = $m[1];
    // Extract the rebuild function to test separately
    $pos = strpos($js, "async function rebuild");
    $end = strpos($js, "async function selectCatColor", $pos);
    if ($pos !== false && $end !== false) {
        $fn = substr($js, $pos, $end - $pos);
        echo "rebuild function: " . strlen($fn) . " chars\n";
        file_put_contents("/tmp/admin_test_fn.js", $fn);
        echo "Written\n";
    }
}
'
# Check if PHP has a JS parser
php -r '
$js = file_get_contents("/tmp/admin_test_fn.js");
// Look for any issues manually
$lines = explode("\n", $js);
foreach ($lines as $i => $line) {
    // Check for Готово
    if (strpos($line, "Готово") !== false) {
        // Show line with byte positions of backticks
        echo "Line " . ($i+1) . ": $line\n";
        $backtick_pos = strpos($line, "`");
        if ($backtick_pos !== false) {
            echo "  First backtick at: $backtick_pos\n";
            $second = strpos($line, "`", $backtick_pos+1);
            if ($second !== false) {
                echo "  Second backtick at: $second\n";
            } else {
                echo "  WARNING: Unclosed backtick!\n";
            }
        }
    }
}
'
