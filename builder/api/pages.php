<?php
require_once __DIR__ . '/../config.php';
require_once __DIR__ . '/../lib/helpers.php';

header('Content-Type: application/json');

if (!is_logged_in()) {
    json_response(['error' => 'Unauthorized'], 401);
}

$action = $_GET['action'] ?? '';

switch ($action) {
    case 'list':
        json_response(list_pages());
        break;

    case 'get':
        $slug = $_GET['slug'] ?? 'index';
        $page = load_page($slug);
        if (!$page) json_response(['error' => 'Page not found'], 404);
        json_response($page);
        break;

    case 'save':
        $slug = $_GET['slug'] ?? 'index';
        $input = json_decode(file_get_contents('php://input'), true);
        if (!$input) json_response(['error' => 'Invalid JSON'], 400);
        
        $existing = load_page($slug);
        if (!$existing) {
            json_response(['error' => 'Page not found'], 404);
        }
        
        $existing['title'] = $input['title'] ?? $existing['title'];
        $existing['blocks'] = $input['blocks'] ?? $existing['blocks'];
        $existing['seo'] = $input['seo'] ?? $existing['seo'];
        
        if (save_page($slug, $existing)) {
            json_response(['success' => true, 'saved_at' => time()]);
        } else {
            json_response(['error' => 'Failed to save'], 500);
        }
        break;

    case 'create':
        $slug = preg_replace('/[^a-z0-9-_]/', '', strtolower($_GET['slug'] ?? ''));
        $title = $_GET['title'] ?? 'New Page';
        if (!$slug) json_response(['error' => 'Invalid slug'], 400);
        if (load_page($slug)) json_response(['error' => 'Page exists'], 409);
        
        $page = [
            'id' => $slug,
            'title' => $title,
            'slug' => $slug,
            'seo' => ['title' => '', 'description' => ''],
            'blocks' => []
        ];
        save_page($slug, $page);
        json_response($page, 201);
        break;

    case 'delete':
        $slug = $_GET['slug'] ?? '';
        $path = DATA_DIR . '/' . basename($slug) . '.json';
        if (file_exists($path)) {
            unlink($path);
            json_response(['success' => true]);
        }
        json_response(['error' => 'Not found'], 404);
        break;

    default:
        json_response(['error' => 'Unknown action'], 400);
}
