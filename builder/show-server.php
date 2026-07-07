<?php
/* Показывает всё, что PHP видит */
header('Content-Type: text/plain; charset=utf-8');
echo "=== _SERVER ===\n";
$keys = ['REQUEST_URI','SCRIPT_NAME','PHP_SELF','REDIRECT_URL','REDIRECT_QUERY_STRING',
         'PATH_INFO','QUERY_STRING','REQUEST_METHOD','DOCUMENT_ROOT','ORIG_PATH_INFO',
         'ORIG_SCRIPT_NAME','REDIRECT_STATUS','REDIRECT_HANDLER','REDIRECT_SCRIPT_NAME',
         'ORIG_PATH_TRANSLATED','GATEWAY_INTERFACE','SERVER_SOFTWARE'];
foreach ($keys as $k) {
    if (isset($_SERVER[$k])) {
        echo "$k: " . $_SERVER[$k] . "\n";
    }
}
echo "\n=== GET ===\n";
print_r($_GET);
echo "\n=== argv ===\n";
print_r($_SERVER['argv'] ?? []);
