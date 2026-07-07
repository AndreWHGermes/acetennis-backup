<?php
/* Показывает, что видит PHP при любом запросе */
header('Content-Type: text/plain; charset=utf-8');

echo "REQUEST_URI: " . ($_SERVER['REQUEST_URI'] ?? 'N/A') . "\n";
echo "QUERY_STRING: " . ($_SERVER['QUERY_STRING'] ?? 'N/A') . "\n";
echo "SCRIPT_NAME: " . ($_SERVER['SCRIPT_NAME'] ?? 'N/A') . "\n";
echo "REDIRECT_URL: " . ($_SERVER['REDIRECT_URL'] ?? 'N/A') . "\n";
echo "REDIRECT_QUERY_STRING: " . ($_SERVER['REDIRECT_QUERY_STRING'] ?? 'N/A') . "\n";
echo "ORIG_PATH_INFO: " . ($_SERVER['ORIG_PATH_INFO'] ?? 'N/A') . "\n";
echo "ORIG_SCRIPT_NAME: " . ($_SERVER['ORIG_SCRIPT_NAME'] ?? 'N/A') . "\n";
echo "SERVER_SOFTWARE: " . ($_SERVER['SERVER_SOFTWARE'] ?? 'N/A') . "\n";
echo "GATEWAY_INTERFACE: " . ($_SERVER['GATEWAY_INTERFACE'] ?? 'N/A') . "\n";
echo "DOCUMENT_ROOT: " . ($_SERVER['DOCUMENT_ROOT'] ?? 'N/A') . "\n";

// Also show what we got
echo "\n--- GET ---\n";
print_r($_GET);
