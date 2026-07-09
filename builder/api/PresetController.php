<?php

function handlePresetRequest(string $method, string $action, ?string $param, array $query, array $body): array {
    $storage = getStorage();

    switch ($action) {
        case 'list':
            return jsonResponse(true, $storage->listPresets());

        case 'get':
            $slug = $param ?? $query['slug'] ?? '';
            if (!$slug) return jsonResponse(false, null, 'Slug required', 400);

            $data = $storage->loadPreset($slug);
            if (!$data) return jsonResponse(false, null, "Preset '{$slug}' not found", 404);

            return jsonResponse(true, $data);

        case 'save':
            $slug = $body['slug'] ?? $query['slug'] ?? transliterate($body['name'] ?? 'preset');
            $preset = [
                'slug' => $slug,
                'name' => $body['name'] ?? 'Preset',
                'type' => $body['type'] ?? 'card',
                'props' => $body['props'] ?? []
            ];

            $storage->savePreset($slug, $preset);
            return jsonResponse(true, $preset);

        default:
            return jsonResponse(false, null, "Unknown action: {$action}", 400);
    }
}
