<?php

function handleBlockRequest(string $method, string $action, ?string $param, array $query, array $body): array {
    $slug = $body['slug'] ?? $query['slug'] ?? '';
    if (!$slug) return jsonResponse(false, null, 'Page slug required', 400);

    $doc = getDocument($slug);
    if (!$doc) return jsonResponse(false, null, "Page '{$slug}' not found", 404);

    $bus = new CommandBus();

    switch ($action) {
        case 'insert':
            $type = $body['type'] ?? '';
            $parentId = $body['parentId'] ?? null;
            $position = $body['position'] ?? -1;

            if (!$type) return jsonResponse(false, null, 'Block type required', 400);

            $node = Node::createDefault($type);
            if (isset($body['props'])) {
                $node->props = array_replace_recursive($node->props, $body['props']);
            }

            $cmd = new InsertNodeCommand($node, $parentId, $position);
            $bus->dispatch($cmd, $doc);
            saveDocument($doc);

            return jsonResponse(true, [
                'node' => $node->toArray(),
                'history' => $bus->getHistory()->toArray()
            ]);

        case 'delete':
            $uuid = $body['uuid'] ?? $query['uuid'] ?? '';
            if (!$uuid) return jsonResponse(false, null, 'Block UUID required', 400);

            $cmd = new DeleteNodeCommand($uuid);
            $bus->dispatch($cmd, $doc);
            saveDocument($doc);

            return jsonResponse(true, ['history' => $bus->getHistory()->toArray()]);

        case 'move':
            $uuid = $body['uuid'] ?? $query['uuid'] ?? '';
            $newParentId = $body['newParentId'] ?? '';
            $position = $body['position'] ?? -1;

            if (!$uuid || !$newParentId) return jsonResponse(false, null, 'uuid and newParentId required', 400);

            $cmd = new MoveNodeCommand($uuid, $newParentId, $position);
            $bus->dispatch($cmd, $doc);
            saveDocument($doc);

            return jsonResponse(true, ['history' => $bus->getHistory()->toArray()]);

        case 'update':
            $uuid = $body['uuid'] ?? $query['uuid'] ?? '';
            $props = $body['props'] ?? [];

            if (!$uuid) return jsonResponse(false, null, 'Block UUID required', 400);
            if (empty($props)) return jsonResponse(false, null, 'Props required', 400);

            $cmd = new UpdateNodeCommand($uuid, $props);
            $bus->dispatch($cmd, $doc);
            saveDocument($doc);

            return jsonResponse(true, [
                'node' => $doc->getNode($uuid)?->toArray(),
                'history' => $bus->getHistory()->toArray()
            ]);

        case 'duplicate':
            $uuid = $body['uuid'] ?? $query['uuid'] ?? '';
            if (!$uuid) return jsonResponse(false, null, 'Block UUID required', 400);

            $cmd = new DuplicateNodeCommand($uuid);
            $bus->dispatch($cmd, $doc);
            saveDocument($doc);

            return jsonResponse(true, ['history' => $bus->getHistory()->toArray()]);

        case 'undo':
            $bus->undo($doc);
            saveDocument($doc);
            return jsonResponse(true, [
                'document' => $doc->toArray(),
                'history' => $bus->getHistory()->toArray()
            ]);

        case 'redo':
            $bus->redo($doc);
            saveDocument($doc);
            return jsonResponse(true, [
                'document' => $doc->toArray(),
                'history' => $bus->getHistory()->toArray()
            ]);

        default:
            return jsonResponse(false, null, "Unknown action: {$action}", 400);
    }
}
