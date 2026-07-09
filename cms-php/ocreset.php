<?php
if (function_exists('opcache_reset')) {
    $result = opcache_reset();
    echo 'opcache_reset: ' . ($result ? 'OK' : 'FAILED');
} else {
    echo 'opcache not available';
}
