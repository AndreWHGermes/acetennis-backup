<?php
// API для управления категориями
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Проверка авторизации
session_start();
if (empty($_SESSION['admin_logged_in'])) {
    http_response_code(403);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

$dataFile = __DIR__ . '/../data/categories.json';

// Категории по умолчанию
$defaultCategories = [
    ['id' => 'main', 'name' => 'Основное', 'order' => 0, 'color' => 'green'],
    ['id' => 'promo', 'name' => 'Акции и предложения', 'order' => 1, 'color' => 'orange'],
    ['id' => 'info', 'name' => 'Полезная информация', 'order' => 2, 'color' => 'gray'],
];

function loadCategories() {
    global $dataFile, $defaultCategories;
    if (!file_exists($dataFile)) {
        file_put_contents($dataFile, json_encode($defaultCategories, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
        return $defaultCategories;
    }
    return json_decode(file_get_contents($dataFile), true) ?: $defaultCategories;
}

function saveCategories($categories) {
    global $dataFile;
    file_put_contents($dataFile, json_encode($categories, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
}

$method = $_SERVER['REQUEST_METHOD'];

if ($method === 'GET') {
    // GET /api/categories.php — список категорий
    echo json_encode(loadCategories(), JSON_UNESCAPED_UNICODE);
    exit;
}

if ($method === 'PUT') {
    // PUT /api/categories.php — обновить список категорий
    $input = json_decode(file_get_contents('php://input'), true);
    if ($input === null) {
        http_response_code(400);
        echo json_encode(['error' => 'Invalid JSON'], JSON_UNESCAPED_UNICODE);
        exit;
    }
    // Ожидается массив: [{id: "main", name: "Основное", order: 0}, ...]
    saveCategories($input);
    echo json_encode(['ok' => true, 'message' => 'Categories updated'], JSON_UNESCAPED_UNICODE);
    exit;
}

if ($method === 'POST') {
    // POST /api/categories.php — переименовать категорию
    // {id: "main", name: "Новое название"}
    $input = json_decode(file_get_contents('php://input'), true);
    if (!$input || !isset($input['id']) || !isset($input['name'])) {
        http_response_code(400);
        echo json_encode(['error' => 'id and name required'], JSON_UNESCAPED_UNICODE);
        exit;
    }
    $categories = loadCategories();
    $found = false;
    foreach ($categories as &$cat) {
        if ($cat['id'] === $input['id']) {
            $cat['name'] = $input['name'];
            $found = true;
            break;
        }
    }
    if (!$found) {
        // Создаём новую категорию
        $categories[] = [
            'id' => $input['id'],
            'name' => $input['name'],
            'order' => count($categories),
            'color' => $input['color'] ?? 'green'
        ];
    }
    // Обновляем цвет если передан
    if (isset($input['color'])) {
        foreach ($categories as &$cat) {
            if ($cat['id'] === $input['id']) {
                $cat['color'] = $input['color'];
                break;
            }
        }
    }
    // Пересортировка
    usort($categories, function($a, $b) {
        return ($a['order'] ?? 0) - ($b['order'] ?? 0);
    });
    saveCategories($categories);
    echo json_encode(['ok' => true, 'message' => 'Category updated'], JSON_UNESCAPED_UNICODE);
    exit;
}

if ($method === 'DELETE') {
    // DELETE /api/categories.php?id=xxx — удалить категорию
    $catId = $_GET['id'] ?? null;
    if (!$catId) {
        http_response_code(400);
        echo json_encode(['error' => 'id parameter required'], JSON_UNESCAPED_UNICODE);
        exit;
    }
    $categories = loadCategories();
    $categories = array_values(array_filter($categories, function($c) use ($catId) {
        return $c['id'] !== $catId;
    }));
    saveCategories($categories);
    echo json_encode(['ok' => true, 'message' => 'Category deleted'], JSON_UNESCAPED_UNICODE);
    exit;
}

http_response_code(405);
echo json_encode(['error' => 'Method not allowed'], JSON_UNESCAPED_UNICODE);
