<?php
$r = file_put_contents("output/test.html", "hello");
echo "Result: " . var_export($r, true) . "\n";
echo "Error: " . (error_get_last()['message'] ?? 'none') . "\n";
