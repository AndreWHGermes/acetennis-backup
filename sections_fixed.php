<?php
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

$dataFile = __DIR__ . '/../data/sections.json';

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
    $input = json_decode(file_get_contents('php://input'), true);
    if (!$input || !isset($input['id'])) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing id']);
        exit;
    }
    $sections = loadSections();
    $found = false;
    foreach ($sections as &$s) {
        if ($s['id'] === $input['id']) {
            // Merge ONLY provided fields - keep existing values for missing fields
            foreach ($input as $key => $val) {
                if ($key !== 'id') {
                    $s[$key] = $val;
                }
            }
            $found = true;
            break;
        }
    }
    if (!$found) {
        $defaults = ['title' => '', 'category' => 'main', 'order' => count($sections), 'icon' => 'file-text', 'html' => '', 'css' => ''];
        $input = array_merge($defaults, $input);
        if (!isset($input['order'])) $input['order'] = count($sections);
        $sections[] = $input;
    }
    saveSections($sections);
    echo json_encode(['ok' => true, 'message' => 'Saved']);

} elseif ($method === 'DELETE') {
    $id = $_GET['id'] ?? '';
    if (!$id) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing id']);
        exit;
    }
    $sections = loadSections();
    $sections = array_values(array_filter($sections, fn($s) => $s['id'] !== $id));
    saveSections($sections);
    echo json_encode(['ok' => true, 'message' => 'Deleted']);

} else {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed']);
}
