<?php
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

$dataFile = __DIR__ . '/../data/categories.json';

function loadCategories() {
    global $dataFile;
    if (!file_exists($dataFile)) {
        $default = [
            ['id' => 'main', 'name' => 'Основное', 'order' => 0],
            ['id' => 'promo', 'name' => 'Акции и предложения', 'order' => 1],
            ['id' => 'info', 'name' => 'Полезная информация', 'order' => 2]
        ];
        return $default;
    }
    return json_decode(file_get_contents($dataFile), true) ?: [];
}

function saveCategories($categories) {
    global $dataFile;
    file_put_contents($dataFile, json_encode($categories, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
}

$method = $_SERVER['REQUEST_METHOD'];

if ($method === 'GET') {
    echo json_encode(loadCategories(), JSON_UNESCAPED_UNICODE);

} elseif ($method === 'POST') {
    $input = json_decode(file_get_contents('php://input'), true);
    if (!$input || !isset($input['id']) || !isset($input['name'])) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing id or name']);
        exit;
    }
    $categories = loadCategories();
    $found = false;
    foreach ($categories as &$c) {
        if ($c['id'] === $input['id']) {
            $c['name'] = $input['name'];
            if (isset($input['order'])) $c['order'] = $input['order'];
            $found = true;
            break;
        }
    }
    if (!$found) {
        $input['order'] = count($categories);
        $categories[] = $input;
    }
    saveCategories($categories);
    echo json_encode(['ok' => true, 'message' => 'Saved']);

} elseif ($method === 'DELETE') {
    $id = $_GET['id'] ?? '';
    if (!$id) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing id']);
        exit;
    }
    $categories = loadCategories();
    $categories = array_values(array_filter($categories, fn($c) => $c['id'] !== $id));
    saveCategories($categories);
    echo json_encode(['ok' => true, 'message' => 'Deleted', 'id' => $id]);

} else {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed']);
}
