<?php

function jsonResponse(bool $success, $data = null, ?string $error = null, int $code = 200): array {
    http_response_code($code);
    return [
        'success' => $success,
        'data' => $data,
        'error' => $error
    ];
}

function getStorage(): FileStorage {
    return new FileStorage('current');
}

function getDocument(string $slug): ?Document {
    $storage = getStorage();
    $data = $storage->loadPage($slug);
    if (!$data) return null;
    return new Document($data);
}

function saveDocument(Document $doc): bool {
    $storage = getStorage();
    return $storage->savePage($doc->slug, $doc->toArray());
}

function generateUuid(): string {
    $chars = 'abcdefghijklmnopqrstuvwxyz0123456789';
    $id = '';
    for ($i = 0; $i < 8; $i++) {
        $id .= $chars[random_int(0, strlen($chars) - 1)];
    }
    return $id;
}

function transliterate(string $text): string {
    $cyr = [
        'а','б','в','г','д','е','ё','ж','з','и','й','к','л','м','н','о','п',
        'р','с','т','у','ф','х','ц','ч','ш','щ','ъ','ы','ь','э','ю','я',
        'А','Б','В','Г','Д','Е','Ё','Ж','З','И','Й','К','Л','М','Н','О','П',
        'Р','С','Т','У','Ф','Х','Ц','Ч','Ш','Щ','Ъ','Ы','Ь','Э','Ю','Я'
    ];
    $lat = [
        'a','b','v','g','d','e','yo','zh','z','i','y','k','l','m','n','o','p',
        'r','s','t','u','f','kh','ts','ch','sh','shch','','y','','e','yu','ya',
        'A','B','V','G','D','E','Yo','Zh','Z','I','Y','K','L','M','N','O','P',
        'R','S','T','U','F','Kh','Ts','Ch','Sh','Shch','','Y','','E','Yu','Ya'
    ];
    $text = str_replace($cyr, $lat, $text);
    $text = preg_replace('/[^a-zA-Z0-9\-\_]/', '-', $text);
    $text = preg_replace('/-+/', '-', $text);
    $text = trim($text, '-');
    return strtolower($text) ?: 'page';
}
