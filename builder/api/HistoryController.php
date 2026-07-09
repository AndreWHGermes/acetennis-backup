<?php

function handleHistoryRequest(string $method, string $action, ?string $param, array $query, array $body): array {
    // История управляется на клиенте через CommandBus
    // Здесь только статус
    $slug = $param ?? $query['slug'] ?? '';
    if (!$slug) return jsonResponse(false, null, 'Slug required', 400);

    switch ($action) {
        case 'status':
            // Информация о возможностях undo/redo
            return jsonResponse(true, [
                'slug' => $slug,
                'engine' => 'client-side',
                'maxStack' => 100
            ]);
        default:
            return jsonResponse(false, null, "Unknown action: {$action}", 400);
    }
}
