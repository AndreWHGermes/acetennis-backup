# PHP Block Content Editing — parse_blocks() + serialize_blocks()

Программное изменение атрибутов Gutenberg-блоков через PHP, минуя редактор WordPress.

## Когда нужно

- **Смена layout у всех слайдеров** — `constrained` → `flex` для устранения padding-конфликта
- **Перекраска Cover блоков** — смена overlayColor/customOverlayColor у N блоков за раз
- **Замена GBM-классов** — массовая миграция между режимами
- **Фикс атрибутов** — batch-обновление dimRatio, loop, backgroundColor и т.д.

## Базовый шаблон

```php
<?php
require_once '/var/www/html/wp-load.php';

$post = get_post(POST_ID);
$content = $post->post_content;

// Разобрать блоки в массив
$blocks = parse_blocks($content);

function processBlocks(&$blocks, $coverCount) {
    foreach ($blocks as &$block) {
        if ($block['blockName'] === 'core/cover') {
            // Меняем атрибуты блоков
            $block['attrs']['overlayColor'] = 'accent';
            $block['attrs']['dimRatio'] = 30;
            unset($block['attrs']['customOverlayColor']);
        }
        if ($block['blockName'] === 'core/group') {
            // Меняем layout
            if (isset($block['attrs']['layout']['type']) && $block['attrs']['layout']['type'] === 'constrained') {
                $block['attrs']['layout'] = ['type' => 'flex', 'flexWrap' => 'nowrap'];
            }
        }
        // Рекурсия во вложенные блоки
        if (!empty($block['innerBlocks'])) {
            processBlocks($block['innerBlocks'], $coverCount);
        }
    }
}

processBlocks($blocks, $coverCount);

// Собрать обратно
$newContent = serialize_blocks($blocks);
wp_update_post(['ID' => POST_ID, 'post_content' => $newContent]);
```

## 🚨 CRITICAL: innerHTML/innerContent — silent block corruption

**Когда вы создаёте новые блоки через `parse_blocks()` + массив (не через HTML-комментарии)**, у блока должны быть корректные свойства `innerHTML` и `innerContent`. Если оставить их пустыми строками/массивами, `serialize_blocks()` сгенерирует некорректный HTML, и блок **бесшумно исчезнет** со страницы вместе со всем вложенным содержимым.

### Пример — правильное создание Cover блока как контейнера

```php
$coverBlock = [
    'blockName' => 'core/cover',
    'attrs' => [
        'overlayColor' => 'accent',
        'dimRatio' => 20,
        'minHeight' => 300,
        'align' => 'full',
        'tagName' => 'div',
    ],
    'innerBlocks' => [
        $headingBlock, // существующий блок (heading)
        $groupBlock,   // существующий блок (group со слайдером)
    ],
    'innerHTML' => '<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background"></span><div class="wp-block-cover__inner-container"></div></div>',
    'innerContent' => [
        0 => '<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background"></span><div class="wp-block-cover__inner-container">',
        'innerBlocks', // маркер — содержимое innerBlocks вставляется сюда
        1 => '</div></div>',
    ],
];
```

**Ключевые правила:**
- `innerHTML` — полный HTML-скелет блока (минимальная разметка для рендера)
- `innerContent` — массив, где строки — это HTML-фрагменты ДО и ПОСЛЕ innerBlocks, а строка `'innerBlocks'` указывает место вставки вложенных блоков
- Если `innerBlocks` пуст, `innerContent` должен быть `[]`, а `innerHTML` — тоже `''`
- **Без правильного `innerContent` с маркером `'innerBlocks'`** — весь блок и его дети исчезают из сериализованного вывода

### Результат ошибки — симптомы

| Признак | Что произошло |
|---|---|
| После `wp_update_post` страница пустая или короче | В `post_content` пусто, потому что `serialize_blocks()` вернул повреждённый HTML |
| `parse_blocks()` показывает блоки, но на фронте их нет | `serialize_blocks()` сгенерировал некорректные комментарии |
| В revisions содержимое есть, но в live — пусто | `wp_post_update` записал пустой `post_content` из-за сломанного serialize |

### Восстановление

```bash
# 1. Найти последнюю ревизию с содержимым
wp db query "SELECT ID, LENGTH(post_content) FROM wp_posts WHERE post_parent=POST_ID ORDER BY ID DESC" 2>/dev/null

# 2. Восстановить из ревизии с ненулевой длиной
# Через PHP:
php -r 'require "/var/www/html/wp-load.php"; $c = get_post(REVISION_ID)->post_content; if(strlen($c)>5000) { wp_update_post(["ID"=>POST_ID,"post_content"=>$c]); echo "OK\n"; }'
```

**Профилактика:** перед вызовом `wp_update_post` всегда проверять длину нового `post_content` — если она меньше 1/10 от исходной, почти наверняка произошла потеря данных.

## Альтернатива: str_replace для точных замен

Когда нужно заменить конкретную JSON-строку, а не обрабатывать каждый блок:

```php
$content = str_replace(
    '"type":"constrained"',
    '"type":"flex","flexWrap":"nowrap"',
    $post->post_content
);
wp_update_post(['ID' => POST_ID, 'post_content' => $content]);
```

**Ограничение:** работает только если JSON-строка точно совпадает. Не подходит для замены по условию (например, только для gbm-slider блоков, а не для всех).

## Регулярка для таргетной замены

```php
$content = preg_replace(
    '/"className":"(gbm-slider[^"]*)","layout":{"type":"constrained"}/',
    '"className":"$1","layout":{"type":"flex","flexWrap":"nowrap"}',
    $content
);
```

## Выполнение в Docker контейнере

Поскольку `wp db query` часто падает (нет mysql CLI), используем PHP напрямую:

```bash
# Вариант 1: копировать PHP скрипт в контейнер
docker cp /tmp/fix.php wp-demo:/tmp/fix.php
docker exec wp-demo php /tmp/fix.php

# Вариант 2: base64 (когда docker cp недоступен)
cat localfile.php | base64 -w0 | ssh host "base64 -d | docker exec -i container sh -c 'cat > /tmp/fix.php'"
ssh host "docker exec container php /tmp/fix.php"
```

## Важные атрибуты Cover блока

| Атрибут | Тип | Назначение |
|---|---|---|
| `overlayColor` | string | Слаг из палитры WordPress (accent, vivid-cyan-blue, и т.д.) |
| `customOverlayColor` | string | HEX цвет (если не из палитры) |
| `dimRatio` | int (0-100) | Непрозрачность оверлея (0 = не виден, 100 = полностью) |
| `gradient` | string | Слаг градиента из палитры |
| `customGradient` | string | CSS-градиент (linear-gradient...) |
| `backgroundColor` | string | Слаг фона до оверлея |
| `customBackgroundColor` | string | HEX фон до оверлея |
| `minHeight` | int | Минимальная высота блока |
| `isDark` | bool | Тёмный ли текст на Cover (влияет на цвет текста) |

**Правило:** если в Cover блоке используется градиент (`customGradient`), установка `overlayColor` перекроет градиент оверлеем. Решение: dimRatio=0 (без затемнения) или не ставить overlayColor.

## Разбор GBM-режима через post_content

Узнать, какие GBM классы установлены на блоках в конкретной странице:

```bash
docker exec wp-demo wp --allow-root post get POST_ID --field=post_content | grep -Eo '"className":"[^"]*"' | sort -u
```

Выведет все уникальные классы на странице.
