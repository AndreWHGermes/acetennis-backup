#!/bin/bash
curl -s -b /tmp/cook3.txt http://localhost/start/admin.php > /tmp/admin_rendered.html
php -r '
$h = file_get_contents("/tmp/admin_rendered.html");
if (preg_match("/<script>\s*\n(.+?)<\/script>/s", $h, $m)) {
    echo "Full script block: " . strlen($m[1]) . " chars\n";
    echo "Inner </script> count: " . substr_count($m[1], "</script>") . "\n";
    echo "Inner </Script> count: " . substr_count(strtolower($m[1]), "</script>") . "\n";
    // Show the END of the matched content
    echo "Last 100 chars: " . substr($m[1], -100) . "\n";
    echo "RegEx matched: " . strlen($m[0]) . " chars total\n";
} else {
    echo "NOT FOUND\n";
    // try less strict
    $sp = strpos($h, "<script>");
    $ep = strpos($h, "</script>", $sp);
    if ($sp !== false && $ep !== false) {
        echo "Manual: script from " . $sp . " to " . $ep . " (" . ($ep-$sp) . " chars)\n";
        echo "Content: " . substr($h, $sp+8, $ep-$sp-8) . "\n";
    }
}
'
