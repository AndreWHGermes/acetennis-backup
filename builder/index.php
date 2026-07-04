<?php
session_start();
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/lib/helpers.php';
require_once __DIR__ . '/lib/render.php';

$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);

// API routes
if (strpos($path, '/api/') === 0) {
    require __DIR__ . '/api/pages.php';
    exit;
}

// Editor
if ($path === '/editor' || strpos($path, '/editor') === 0) {
    if (!is_logged_in()) {
        header('Location: /admin');
        exit;
    }
    require __DIR__ . '/editor/index.php';
    exit;
}

// Admin
if ($path === '/admin' || strpos($path, '/admin/') === 0) {
    require __DIR__ . '/admin/index.php';
    exit;
}

// Public page render
$slug = isset($_GET['page']) ? $_GET['page'] : 'index';
$page = load_page($slug);

if (!$page) {
    http_response_code(404);
    $page = ['title' => '404 Not Found', 'blocks' => []];
}

$blocks_html = render_blocks($page['blocks'] ?? [], false);
$page_title = htmlspecialchars($page['title'] ?? SITE_TITLE);
$seo_title = htmlspecialchars($page['seo']['title'] ?? $page_title);
$seo_desc = htmlspecialchars($page['seo']['description'] ?? SITE_DESC);

?><!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><?= $seo_title ?></title>
    <meta name="description" content="<?= $seo_desc ?>">
    <link rel="stylesheet" href="/css/site.css">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <?= $blocks_html ?>
    <script src="/js/preview.js"></script>
</body>
</html>
