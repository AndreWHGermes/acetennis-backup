<?php
// API для управления секциями — единая точка
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
header('Cache-Control: no-cache, no-store, must-revalidate');
header('Pragma: no-cache');
header('Expires: 0');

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

$dataFile = __DIR__ . '/../data/sections.json';
$catFile = __DIR__ . '/../data/categories.json';

function loadSections() {
    global $dataFile;
    if (!file_exists($dataFile)) return [];
    return json_decode(file_get_contents($dataFile), true) ?: [];
}

function saveSections($sections) {
    global $dataFile;
    file_put_contents($dataFile, json_encode($sections, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
}

$method = $_SERVER['REQUEST_METHOD'];

if ($method === 'GET') {
    echo json_encode(loadSections(), JSON_UNESCAPED_UNICODE);

} elseif ($method === 'POST') {
    // POST /api/sections.php — создать секцию
    $input = json_decode(file_get_contents('php://input'), true);
    if (!$input || !isset($input['id'])) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing id']);
        exit;
    }
    $sections = loadSections();
    
    // Если уже существует, отвечаем как PUT
    $found = false;
    foreach ($sections as &$s) {
        if ($s['id'] === $input['id']) {
            foreach ($input as $k => $v) {
                $s[$k] = $v;
            }
            $found = true;
            break;
        }
    }
    
    if (!$found) {
        $input['order'] = count($sections);
        $defaults = [
            'html' => '<h2 class="section-title">' . ($input['title'] ?? $input['id']) . '</h2><p>Наполнение...</p>',
            'css' => '',
            'icon' => 'file-text',
            'category' => 'main'
        ];
        foreach ($defaults as $k => $v) {
            if (!isset($input[$k])) $input[$k] = $v;
        }
        $sections[] = $input;
    }
    
    saveSections($sections);
    echo json_encode(['ok' => true, 'message' => $found ? 'Updated' : 'Created']);

} elseif ($method === 'PUT') {
    // PUT /api/sections.php — обновить секцию (частичное обновление)
    // PUT /api/sections.php?rename=NEW_ID — переименовать ID секции
    $input = json_decode(file_get_contents('php://input'), true);
    if (!$input || !isset($input['id'])) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing id']);
        exit;
    }
    
    $rename = $_GET['rename'] ?? null;
    
    $sections = loadSections();
    $found = false;
    foreach ($sections as &$s) {
        if ($s['id'] === $input['id']) {
            // Если есть rename — меняем ID
            if ($rename) {
                $s['id'] = $rename;
                // Обновляем id в переданных данных если есть
                unset($input['id']);
            }
            foreach ($input as $k => $v) {
                $s[$k] = $v;
            }
            $found = true;
            break;
        }
    }
    if (!$found) {
        http_response_code(404);
        echo json_encode(['error' => 'Section not found']);
        exit;
    }
    saveSections($sections);
    echo json_encode(['ok' => true, 'message' => 'Updated']);

} elseif ($method === 'DELETE') {
    // DELETE /api/sections.php?id=xxx — удалить секцию
    $id = $_GET['id'] ?? '';
    if (!$id) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing id']);
        exit;
    }
    $sections = loadSections();
    $sections = array_values(array_filter($sections, fn($s) => $s['id'] !== $id));
    
    // Переиндексировать order
    foreach ($sections as $i => &$s) {
        $s['order'] = $i;
    }
    
    saveSections($sections);
    echo json_encode(['ok' => true, 'message' => 'Deleted', 'remaining' => count($sections)]);

} else {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed']);
}