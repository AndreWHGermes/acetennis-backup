<?php
// Временный скрипт для деплоя editor.html
$src = __DIR__ . '/../data/editor.html';
$dst = __DIR__ . '/../editor.html';

if (!file_exists($src)) {
    echo json_encode(['ok' => false, 'error' => 'Source not found: ' . $src]);
    exit;
}

$content = file_get_contents($src);
if ($content === false || empty($content)) {
    echo json_encode(['ok' => false, 'error' => 'Empty source']);
    exit;
}

$written = file_put_contents($dst, $content);
if ($written === false) {
    echo json_encode(['ok' => false, 'error' => 'Failed to write to ' . $dst]);
    exit;
}

echo json_encode([
    'ok' => true,
    'message' => 'Editor deployed',
    'size' => $written,
    'source' => $src,
    'dest' => $dst
]);
