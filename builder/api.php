<?php
/**
 * API Router — единая точка входа для всех API-запросов.
 * Запрос: api.php?action=xxx&resource=yyy
 * Или ЧПУ: /api/resource/action
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Автозагрузка классов
spl_autoload_register(function ($class) {
    $paths = [
        __DIR__ . '/src/Core/' . $class . '.php',
        __DIR__ . '/src/Storage/' . $class . '.php',
        __DIR__ . '/src/Engines/' . $class . '.php',
        __DIR__ . '/src/DnD/' . $class . '.php',
        __DIR__ . '/src/Presets/' . $class . '.php',
    ];
    foreach ($paths as $path) {
        if (file_exists($path)) {
            require_once $path;
            return;
        }
    }
});

require_once __DIR__ . '/api/helpers.php';

// === Роутинг ===

$method = $_SERVER['REQUEST_METHOD'];
$uri = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$query = $_GET;
$body = json_decode(file_get_contents('php://input'), true) ?? [];

try {
    $response = handleRequest($method, $uri, $query, $body);
    echo json_encode($response, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => $e->getMessage(),
        'data' => null
    ], JSON_UNESCAPED_UNICODE);
}

// === Обработчик ===

function handleRequest(string $method, string $uri, array $query, array $body): array {
    // Нормализуем URI: /api/page/list → ['page', 'list']
    $uri = trim($uri, '/');
    $parts = explode('/', $uri);

    // Убираем 'api/' из начала если есть
    if (isset($parts[0]) && $parts[0] === 'api') {
        array_shift($parts);
    }
    if (isset($parts[0]) && $parts[0] === 'api.php') {
        array_shift($parts);
    }

    // Если через query-string: ?action=list&resource=page
    if (empty($parts[0]) && isset($query['action'])) {
        $parts = [$query['resource'] ?? 'page', $query['action']];
    }

    $resource = $parts[0] ?? 'page';
    $action = $parts[1] ?? 'list';
    $param = $parts[2] ?? null;

    require_once __DIR__ . '/api/PageController.php';

    switch ($resource) {
        case 'page':
        case 'pages':
            return handlePageRequest($method, $action, $param, $query, $body);

        case 'block':
        case 'blocks':
            require_once __DIR__ . '/api/BlockController.php';
            return handleBlockRequest($method, $action, $param, $query, $body);

        case 'build':
            require_once __DIR__ . '/api/BuildController.php';
            return handleBuildRequest($method, $action, $param, $query, $body);

        case 'component':
        case 'components':
            require_once __DIR__ . '/api/ComponentController.php';
            return handleComponentRequest($method, $action, $param, $query, $body);

        case 'preset':
        case 'presets':
            require_once __DIR__ . '/api/PresetController.php';
            return handlePresetRequest($method, $action, $param, $query, $body);

        case 'history':
            require_once __DIR__ . '/api/HistoryController.php';
            return handleHistoryRequest($method, $action, $param, $query, $body);

        default:
            http_response_code(404);
            return ['success' => false, 'error' => "Unknown resource: {$resource}", 'data' => null];
    }
}
