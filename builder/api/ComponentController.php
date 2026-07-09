<?php

function handleComponentRequest(string $method, string $action, ?string $param, array $query, array $body): array {
    $storage = getStorage();

    switch ($action) {
        case 'list':
            return jsonResponse(true, $storage->listComponents());

        case 'get':
            $uuid = $param ?? $query['uuid'] ?? '';
            if (!$uuid) return jsonResponse(false, null, 'UUID required', 400);

            $data = $storage->loadComponent($uuid);
            if (!$data) return jsonResponse(false, null, "Component '{$uuid}' not found", 404);

            return jsonResponse(true, $data);

        case 'save':
            $uuid = $body['uuid'] ?? $query['uuid'] ?? generateUuid();
            $name = $body['name'] ?? 'Component';
            $type = $body['type'] ?? 'section';

            $component = [
                'uuid' => $uuid,
                'name' => $name,
                'type' => $type,
                'nodes' => $body['nodes'] ?? [],
                'props' => $body['props'] ?? []
            ];

            $storage->saveComponent($uuid, $component);
            return jsonResponse(true, $component);

        case 'delete':
            $uuid = $param ?? $query['uuid'] ?? '';
            if (!$uuid) return jsonResponse(false, null, 'UUID required', 400);

            $storage->deleteComponent($uuid);
            return jsonResponse(true, ['uuid' => $uuid]);

        default:
            return jsonResponse(false, null, "Unknown action: {$action}", 400);
    }
}
