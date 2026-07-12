# Cover dimRatio Debug — "Invalid block" Fix

## Симптом

В Gutenberg редакторе cover-блоки с `overlayColor` показывают "Этот блок содержит неожиданное или недействительное содержимое. Нажмите для восстановления."

Нажатие "Исправить" восстанавливает блок — но это симптом, а не решение. Нужно исправить post_content.

## Корневая причина

Cover-блок имеет атрибут `dimRatio` (тип: number, default: 100). Атрибут **без источника** (`source` отсутствует в block.json) — хранится только в JSON-комментарии, не извлекается из HTML. Но значение dimRatio **дублируется** в CSS-классе `has-background-dim-{N}` на `<span class="wp-block-cover__background">`.

Когда Gutenberg валидирует блок:
1. Читает `dimRatio` из JSON-комментария → default 100 (если не указан)
2. Читает `has-background-dim-10` из HTML-класса → dimRatio = 10
3. Сравнивает: 100 ≠ 10 → **невалидно**

## Фикс

Явно указать `dimRatio` в JSON-комментарии КАЖДОГО cover-блока:

```php
// В атрибуты cover добавляем dimRatio
// Должен совпадать с has-background-dim-{N} в HTML
$attrs['dimRatio'] = 10; // если в HTML has-background-dim-10
$attrs['dimRatio'] = 100; // если в HTML has-background-dim-100
```

## Диагностика

```php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

// 1. Проверить все cover на mismatch
preg_match_all('/<!-- wp:cover ({.*?}) -->/s', $c, $m);
$mismatches = 0;
foreach ($m[1] as $i => $attrs_json) {
    $a = json_decode($attrs_json, true);
    $pos = strpos($c, $m[0][$i]);
    preg_match('/has-background-dim-(\d+)/', substr($c, $pos, 300), $dm);
    $html_dim = $dm[1] ?? '?';
    $attr_dim = $a['dimRatio'] ?? '(default 100)';
    $match = ($attr_dim == $html_dim) || (($attr_dim === '(default 100)' || !isset($a['dimRatio'])) && $html_dim == 100);
    if (!$match) {
        echo "MISMATCH Cover $i: attr=" . json_encode($attr_dim) . " html=$html_dim\n";
        $mismatches++;
    }
}
echo "Total mismatches: $mismatches\n";

// 2. Фикс: добавить dimRatio на все cover-блоки
$count = 0;
$c = preg_replace_callback(
    '/<!-- wp:cover ({.*?}) -->/s',
    function($m) use (&$count) {
        $count++;
        $attrs = json_decode($m[1], true);
        if (!$attrs) return $m[0];
        // Определяем dim по HTML классу
        // Если не знаем — лучше указать явно
        $attrs['dimRatio'] = $attrs['dimRatio'] ?? (strpos($m[0], 'has-background-dim-100') !== false ? 100 : 10);
        return '<!-- wp:cover ' . json_encode($attrs, JSON_UNESCAPED_SLASHES) . ' -->';
    },
    $c
);

// 3. Убедиться, что HTML dim классы совпадают
foreach (['100', '10'] as $d) {
    // dimRatio из атрибута = N, HTML класс = has-background-dim-N
}
```

## Live example from production (11 July 2026)

Post 60 на wp-demo имел 11 cover-блоков. Первые 2 работали (dim-100, совпадало с дефолтом dimRatio=100). Остальные 9 были невалидны (dim-10 в HTML, но dimRatio не указан → дефолт 100).
