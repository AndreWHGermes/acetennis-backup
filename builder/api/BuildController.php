<?php

function handleBuildRequest(string $method, string $action, ?string $param, array $query, array $body): array {
    $storage = getStorage();

    switch ($action) {
        case 'start':
        case 'run':
            // Заглушка — будет наполнена когда BuildEngine готов
            $pages = $storage->listPages();
            $buildDir = __DIR__ . '/../projects/current/build/';
            if (!is_dir($buildDir)) mkdir($buildDir, 0755, true);

            $result = [
                'pages' => count($pages),
                'output' => $buildDir,
                'status' => 'ok',
                'time' => date('c')
            ];

            return jsonResponse(true, $result);

        case 'status':
            $buildDir = __DIR__ . '/../projects/current/build/';
            $exists = is_dir($buildDir);
            return jsonResponse(true, ['ready' => $exists, 'path' => realpath($buildDir) ?: '']);

        default:
            return jsonResponse(false, null, "Unknown action: {$action}", 400);
    }
}
