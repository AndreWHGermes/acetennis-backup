<?php
/**
 * AI Page Builder — Helpers
 * Вспомогательные функции: авторизация, CRUD страниц, транслитерация
 */

function transliterate(string $text): string {
    $map = [
        'а'=>'a','б'=>'b','в'=>'v','г'=>'g','д'=>'d','е'=>'e','ё'=>'e',
        'ж'=>'zh','з'=>'z','и'=>'i','й'=>'y','к'=>'k','л'=>'l','м'=>'m',
        'н'=>'n','о'=>'o','п'=>'p','р'=>'r','с'=>'s','т'=>'t','у'=>'u',
        'ф'=>'f','х'=>'kh','ц'=>'ts','ч'=>'ch','ш'=>'sh','щ'=>'shch',
        'ъ'=>'','ы'=>'y','ь'=>'','э'=>'e','ю'=>'yu','я'=>'ya',
        'А'=>'a','Б'=>'b','В'=>'v','Г'=>'g','Д'=>'d','Е'=>'e','Ё'=>'e',
        'Ж'=>'zh','З'=>'z','И'=>'i','Й'=>'y','К'=>'k','Л'=>'l','М'=>'m',
        'Н'=>'n','О'=>'o','П'=>'p','Р'=>'r','С'=>'s','Т'=>'t','У'=>'u',
        'Ф'=>'f','Х'=>'kh','Ц'=>'ts','Ч'=>'ch','Ш'=>'sh','Щ'=>'shch',
        'Ъ'=>'','Ы'=>'y','Ь'=>'','Э'=>'e','Ю'=>'yu','Я'=>'ya',
        ' '=>'-','–'=>'-','—'=>'-'
    ];
    $text = strtr($text, $map);
    $text = preg_replace('/[^a-z0-9-_]/i', '', $text);
    $text = preg_replace('/-+/', '-', $text);
    $text = trim($text, '-');
    return strtolower($text);
}

function is_logged_in(): bool {
    if (DEV_MODE) return true;
    return isset($_SESSION['logged_in']) && $_SESSION['logged_in'] === true;
}

function json_response($data, int $code = 200): void {
    http_response_code($code);
    header('Content-Type: application/json');
    echo json_encode($data, JSON_UNESCAPED_UNICODE);
    exit;
}

function load_page(string $slug): ?array {
    $path = DATA_DIR . '/' . basename($slug) . '.json';
    if (!file_exists($path)) return null;
    return json_decode(file_get_contents($path), true);
}

function save_page(string $slug, array $data): bool {
    $path = DATA_DIR . '/' . basename($slug) . '.json';
    return file_put_contents($path, json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)) !== false;
}

function list_pages(): array {
    $pages = [];
    foreach (glob(DATA_DIR . '/*.json') as $file) {
        $data = json_decode(file_get_contents($file), true);
        $pages[] = [
            'slug' => basename($file, '.json'),
            'title' => $data['title'] ?? basename($file, '.json'),
            'updated' => filemtime($file)
        ];
    }
    usort($pages, fn($a, $b) => $b['updated'] <=> $a['updated']);
    return $pages;
}
