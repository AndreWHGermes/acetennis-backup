<?php
// API для конфигурации сайта (шапка, футер, модалки)
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, OPTIONS');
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

$dataFile = __DIR__ . '/../data/config.json';

function loadConfig() {
    global $dataFile;
    $default = [
        'header' => [
            'logo' => '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 127.43 36.71" style="height:28px;width:auto;display:block"><g><path fill="#293753" d="M97.71,8.59c-1.41,0-2.89,1.02-3.3,2.28l-7.78,23.55c-0.42,1.26,0.39,2.29,1.79,2.29h29.72l2.29-6.92h-18.3c-0.98,0-1.54-0.71-1.25-1.59l0.69-2.08h18.44l2.29-6.92h-18.44l0.69-2.08c0.29-0.88,1.32-1.59,2.3-1.59h18.3l2.29-6.92H97.71z"/><path fill="#293753" d="M63.03,8.59c-1.41,0-2.89,1.02-3.3,2.28l-7.78,23.55c-0.42,1.26,0.39,2.29,1.79,2.29h29.72l2.29-6.92h-18.3c-0.98,0-1.54-0.71-1.25-1.59l3.66-11.08c0.29-0.88,1.32-1.59,2.3-1.59h18.3l2.29-6.92H63.03z"/><path fill="#293753" d="M44.53,9.87l-8.86,26.83h10.59c1.4,0,2.86-1.01,3.28-2.27L60.91,0L44.53,9.87z"/><polygon fill="#82B343" points="0,36.71 33.22,36.71 35.51,29.78 27.08,29.78 37.6,23.44 41.47,11.71"/></g></svg>',
            'schoolName' => 'Школа тенниса «Эйс»',
            'subtitle' => 'Инструкция по записи и посещению занятий'
        ],
        'footer' => [
            'enabled' => true,
            'html' => '<p style="text-align:center;font-size:13px;color:var(--text3);padding:24px 0 12px;border-top:1px solid var(--border);margin-top:20px">© Школа тенниса «Эйс»</p>'
        ]
    ];
    if (!file_exists($dataFile)) {
        file_put_contents($dataFile, json_encode($default, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
        return $default;
    }
    return json_decode(file_get_contents($dataFile), true) ?: $default;
}

function saveConfig($config) {
    global $dataFile;
    file_put_contents($dataFile, json_encode($config, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
}

$method = $_SERVER['REQUEST_METHOD'];

if ($method === 'GET') {
    echo json_encode(loadConfig(), JSON_UNESCAPED_UNICODE);
} elseif ($method === 'POST' || $method === 'PUT') {
    $input = json_decode(file_get_contents('php://input'), true);
    if ($input === null) {
        http_response_code(400);
        echo json_encode(['error' => 'Invalid JSON']);
        exit;
    }
    saveConfig($input);
    echo json_encode(['ok' => true, 'message' => 'Config saved']);
} else {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed']);
}
