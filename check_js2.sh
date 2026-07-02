#!/bin/bash
curl -s -b /tmp/cook3.txt http://localhost/start/admin.php > /tmp/admin_rendered.html
php -r '
$h = file_get_contents("/tmp/admin_rendered.html");
if (preg_match("/<script>\s*\n(.+?)<\/script>/s", $h, $m)) {
    $js = $m[1];
    file_put_contents("/tmp/admin_script.js", $js);
    echo "Written " . strlen($js) . " bytes to /tmp/admin_script.js\n";
}
'
# Check with node
node --check /tmp/admin_script.js 2>&1
echo "Node check exit: $?"
