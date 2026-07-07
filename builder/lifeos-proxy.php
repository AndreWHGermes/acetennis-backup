<?php
/* Универсальный LifeOS-прокси: проверяет все возможные источники пути */
$target = 'http://localhost:7777';

// Пытаемся определить путь
$path = '/';

// 1. Из GET-параметра __lifeos
if (!empty($_GET['__lifeos'])) {
    $path = $_GET['__lifeos'];
}
// 2. Из REQUEST_URI
else {
    $uri = $_SERVER['REQUEST_URI'] ?? '/';
    // Убираем query string
    $uri_path = parse_url($uri, PHP_URL_PATH) ?: '/';
    // Если путь содержит /lifeos, извлекаем что после
    if (strpos($uri_path, '/lifeos') === 0) {
        $path = substr($uri_path, 7) ?: '/';
    }
}

// Если путь пустой — ставим /
if (empty($path)) $path = '/';

$query = $_SERVER['QUERY_STRING'] ?? '';
// Убираем __lifeos из query string если есть
$query = preg_replace('/&?__lifeos=[^&]*/', '', $query);

$url = $target . $path;
if ($query) $url .= (strpos($url, '?') === false ? '?' : '&') . $query;

// Проксируем
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => $url,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_FOLLOWLOCATION => true,
    CURLOPT_TIMEOUT => 15,
    CURLOPT_CONNECTTIMEOUT => 3,
]);

$response = @curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$contentType = curl_getinfo($ch, CURLINFO_CONTENT_TYPE);
$error = curl_error($ch);
curl_close($ch);

header('X-LifeOS-Proxy: true');
header('X-LifeOS-Path: ' . $url);

if ($response === false || $response === '') {
    http_response_code(502);
    header('Content-Type: text/html; charset=utf-8');
    echo "<html><body><h2>LifeOS недоступен</h2><p>$error</p><p>URL: " . htmlspecialchars($url) . "</p></body></html>";
    exit;
}

http_response_code($httpCode);
if ($contentType) header('Content-Type: ' . $contentType);
echo $response;
