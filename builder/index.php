<?php
/**
 * Главный роутер.
 * Перенаправляет /admin → admin.html, /editor → editor.html
 * Всё остальное — index.html (публичная страница)
 */

$uri = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$uri = trim($uri, '/');

switch ($uri) {
    case 'admin':
    case 'admin/':
        require __DIR__ . '/admin.html';
        break;
    case 'editor':
    case 'editor/':
        require __DIR__ . '/editor.html';
        break;
    default:
        // Если запрошен существующий файл — отдаём его
        if ($uri && file_exists(__DIR__ . '/' . $uri)) {
            return false; // Apache отдаст сам
        }
        require __DIR__ . '/index.html';
        break;
}
