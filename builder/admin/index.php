<?php
session_start();
require_once __DIR__ . '/../config.php';
require_once __DIR__ . '/../lib/helpers.php';
require_once __DIR__ . '/../lib/render.php';

$action = isset($_GET['action']) ? $_GET['action'] : 'login';

// Handle login
if ($_SERVER['REQUEST_METHOD'] === 'POST' && $action === 'login') {
    $password = $_POST['password'] ?? '';
    if (password_verify($password, ADMIN_PASSWORD_HASH)) {
        $_SESSION['logged_in'] = true;
    } else {
        $_SESSION['login_error'] = 'Wrong password';
    }
    header('Location: /admin');
    exit;
}

// Handle logout
if ($action === 'logout') {
    session_destroy();
    header('Location: /admin');
    exit;
}

// Handle create page
if ($_SERVER['REQUEST_METHOD'] === 'POST' && $action === 'create' && is_logged_in()) {
    $slug = preg_replace('/[^a-z0-9-_]/', '', strtolower($_POST['slug'] ?? ''));
    $title = $_POST['title'] ?? 'New Page';
    if (!$slug) $slug = transliterate($title);
    if ($slug && !load_page($slug)) {
        save_page($slug, [
            'id' => $slug,
            'title' => $title,
            'slug' => $slug,
            'seo' => ['title' => '', 'description' => ''],
            'blocks' => []
        ]);
    }
    header('Location: /admin');
    exit;
}

if (!is_logged_in()) {
    $error = $_SESSION['login_error'] ?? '';
    $_SESSION['login_error'] = '';
    if (!DEV_MODE) {
        ?><!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login — Page Builder</title>
    <link rel="stylesheet" href="/css/editor.css">
</head>
<body class="admin-login">
    <div class="login-box">
        <h1>Page Builder</h1>
        <form method="post" action="/admin?action=login">
            <input type="password" name="password" placeholder="Password" autofocus>
            <button type="submit">Login</button>
            <?php if ($error): ?><p class="error"><?= htmlspecialchars($error) ?></p><?php endif; ?>
        </form>
    </div>
</body>
</html><?php
        exit;
    }
    $_SESSION['logged_in'] = true;
    header('Location: /admin');
    exit;
}

// Admin panel
$pages = list_pages();
$page_title = SITE_TITLE . ' — Admin';

?><!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><?= $page_title ?></title>
    <link rel="stylesheet" href="/css/editor.css">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body class="admin-page">
    <header class="admin-header">
        <h1>AI Page Builder</h1>
        <span class="admin-badge"><?= DEV_MODE ? '⚡ Dev Mode' : '🔒 Live' ?></span>
        <nav>
            <a href="/">View Site</a>
            <a href="/admin?action=logout">Logout</a>
        </nav>
    </header>
    <main class="admin-main">
        <div class="admin-toolbar">
            <h2>Pages</h2>
            <button class="btn-primary" onclick="document.getElementById('newPageForm').classList.toggle('show')">+ New Page</button>
        </div>
        
        <form id="newPageForm" class="new-page-form" method="post" action="/admin?action=create">
            <input type="text" name="title" placeholder="Page Title" required>
            <input type="text" name="slug" placeholder="page-slug" required pattern="[a-z0-9-_]+">
            <button type="submit" class="btn-primary">Create</button>
        </form>

        <div class="pages-grid">
            <?php foreach ($pages as $p): ?>
                <div class="page-card">
                    <h3><?= htmlspecialchars($p['title']) ?></h3>
                    <span class="page-slug">/<?= htmlspecialchars($p['slug']) ?></span>
                    <span class="page-date"><?= date('d.m.Y H:i', $p['updated']) ?></span>
                    <div class="page-actions">
                        <a href="/?page=<?= $p['slug'] ?>" target="_blank" class="btn-sm">View</a>
                        <a href="/editor?page=<?= $p['slug'] ?>" class="btn-sm btn-primary">Edit</a>
                    </div>
                </div>
            <?php endforeach; ?>
            <?php if (empty($pages)): ?>
                <p class="empty">No pages yet. Create your first page.</p>
            <?php endif; ?>
        </div>
    </main>
</body>
</html>
