# Cover Background Span — Debug Journal

## Симптом
Блоки `core/cover` показывают «This block contains unexpected or invalid content» в редакторе Gutenberg.

## Причина
Когда у cover-блока есть `overlayColor` (даже без `url`), JS `save()` функция **обязательно** выводит:

```html
<span aria-hidden="true" class="wp-block-cover__background has-{color}-background-color has-background-dim-{N} has-background-dim"></span>
```

Если PHP-сгенерированный HTML не содержит этот спан — Gutenberg detects mismatch → invalid block.

## Обнаружение

1. Сравнить innerHTML cover-блока с тем, что ожидает `save()`:
```php
$b = parse_blocks($content)[0]; // find a cover block
$has_span = strpos($b['innerHTML'], 'wp-block-cover__background');
```

2. Проверить round-trip:
```php
$content = get_post($id)->post_content;
$serialized = serialize_blocks(parse_blocks($content));
// OK ≠ valid blocks — только стабильность парсинга
```

3. Открыть редактор и проверить `document.querySelectorAll('.block-editor-warning')` — даже 1 warning = проблема.

## Правила для innerHTML cover

| Условие | innerHTML |
|---------|-----------|
| `overlayColor` есть, `url` нет | `<div class="wp-block-cover"><span ... has-background-dim-10 has-background-dim></span><div class="wp-block-cover__inner-container">...` |
| `overlayColor` + `url` + `dimRatio:50` | `<div class="wp-block-cover"><span ... has-background-dim-5 has-background-dim></span><img ...><div class="wp-block-cover__inner-container">...` |
| Нет `overlayColor` | Без спана. `<div class="wp-block-cover">...` |

## Важно: innerContent vs innerHTML

При модификации через `parse_blocks()` → `serialize_blocks()`, НЕ менять `innerHTML`.
`serialize_blocks()` использует `innerContent[]` для реконструкции HTML:

```php
// ✅ Правильно
$block['innerContent'][0] = str_replace(
    '<div class="wp-block-cover">',
    '<div class="wp-block-cover">' . $span,
    $block['innerContent'][0]
);

// ❌ Не работает — serialize_blocks() игнорирует innerHTML
$block['innerHTML'] = $new_html;
```

## Autosave revision trap

Когда пользователь видит invalid block и нажимает «Attempt Recovery», Gutenberg создаёт **autosave revision** с модифицированным (восстановленным) контентом. Редактор показывает эту ревизию, а не опубликованную версию.

**Fix:** удалить битую ревизию:
```php
wp_delete_post_revision($revision_id);
```
И перезагрузить редактор (Ctrl+F5).
