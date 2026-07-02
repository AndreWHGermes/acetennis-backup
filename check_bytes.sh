#!/bin/bash
curl -s -b /tmp/cook3.txt http://localhost/start/admin.php > /tmp/admin_rendered.html
php -r '
$h = file_get_contents("/tmp/admin_rendered.html");
if (preg_match("/<script>\s*\n(.+?)<\/script>/s", $h, $m)) {
    $js = $m[1];
    // Check around position 12413
    $pos = 12413;
    echo "Bytes around $pos:\n";
    for ($i = -20; $i <= 30; $i++) {
        $p = $pos + $i;
        if ($p >= 0 && $p < strlen($js)) {
            $ch = $js[$p];
            $ord = ord($ch);
            printf("  %+3d: 0x%02x %s\n", $i, $ord, $ch === "\n" ? "\\n" : ($ch === "\r" ? "\\r" : ($ch === "`" ? "BACKTICK" : ($ch === "$" ? "DOLLAR" : $ch))));
        }
    }
}
'
