<?php

function handlePageRequest(string $method, string $action, ?string $param, array $query, array $body): array {
    $storage = getStorage();

    switch ($action) {
        case 'list':
            $pages = $storage->listPages();
            return jsonResponse(true, $pages);

        case 'get':
            $slug = $param ?? $query['slug'] ?? '';
            if (!$slug) return jsonResponse(false, null, 'Slug required', 400);

            $data = $storage->loadPage($slug);
            if (!$data) return jsonResponse(false, null, "Page '{$slug}' not found", 404);

            return jsonResponse(true, $data);

        case 'create':
            $title = $body['title'] ?? $query['title'] ?? 'Новая страница';
            $slug = $body['slug'] ?? $query['slug'] ?? '';
            if (!$slug) $slug = transliterate($title);

            // Проверяем уникальность
            if ($storage->loadPage($slug)) {
                $slug = $slug . '-' . generateUuid();
            }

            $doc = new Document([
                'id' => $slug,
                'title' => $title,
                'slug' => $slug,
                'seo' => ['title' => $title, 'description' => ''],
                'nodes' => []
            ]);

            $storage->savePage($slug, $doc->toArray());
            return jsonResponse(true, $doc->toArray(), null, 201);

        case 'save':
            $slug = $body['slug'] ?? $query['slug'] ?? $param;
            if (!$slug) return jsonResponse(false, null, 'Slug required', 400);

            $data = $body;
            if (isset($data['nodes']) && is_array($data['nodes'])) {
                // Принимаем как плоский массив узлов
                $doc = new Document($data);
            } else {
                // Частичное обновление
                $existing = $storage->loadPage($slug);
                if (!$existing) {
                    $doc = new Document(['id' => $slug, 'slug' => $slug, 'title' => $slug]);
                } else {
                    $doc = new Document($existing);
                }
                if (isset($body['title'])) $doc->title = $body['title'];
                if (isset($body['seo'])) $doc->seo = array_merge($doc->seo, $body['seo']);
            }

            $storage->savePage($slug, $doc->toArray());
            return jsonResponse(true, $doc->toArray());

        case 'delete':
            $slug = $param ?? $query['slug'] ?? '';
            if (!$slug) return jsonResponse(false, null, 'Slug required', 400);

            $storage->deletePage($slug);
            return jsonResponse(true, ['slug' => $slug]);

        default:
            return jsonResponse(false, null, "Unknown action: {$action}", 400);
    }
}
