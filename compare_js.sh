#!/bin/bash
php -r '
$h = file_get_contents("/var/www/html/index.php");
if (preg_match("/<script>\s*\n(.+?)<\/script>/s", $h, $m)) {
    echo "ORIGINAL JS: " . strlen($m[1]) . " chars\n";
    file_put_contents("/tmp/orig_js.js", $m[1]);
}
$h2 = file_get_contents("/var/www/html/start/admin.php");
if (preg_match("/<script>\s*\n(.+?)<\/script>/s", $h2, $m2)) {
    echo "ADMIN JS: " . strlen($m2[1]) . " chars\n";
    file_put_contents("/tmp/admin_js.js", $m2[1]);
}
'
diff /tmp/orig_js.js /tmp/admin_js.js | head -20
echo "---"
diff <(md5sum /tmp/orig_js.js) <(md5sum /tmp/admin_js.js)
