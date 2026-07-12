# Gutenberg Block Validity — Grid+Cards Test Page Recipe

## Когда использовать

Блоки в редакторе показывают «Восстановить контент / This block contains unexpected or invalid content» после того, как вы их создали программно (через `wp_insert_post()` или импорт). Нужно проверить, **почему** блоки невалидны.

## Теория

Gutenberg распознаёт блок по паре HTML-комментариев `<!-- wp:name ... -->` и `<!-- /wp:name -->`, и ожидает, что HTML-разметка между ними точно соответствует тому, что возвращает `save()` функция этого блока. Если HTML-обёртка не совпадает → «Invalid block».

## Протокол создания тестовой страницы

### Шаг 1 — Написать PHP-скрипт с эталонными блоками

Используй полную, заведомо корректную разметку — как её генерирует Gutenberg после нажатия «Save» на заведомо рабочей странице.

**Ключевые принципы разметки:**

- Group блоки с карточками (`<!-- wp:group {"className":"card"} -->`) — внутри могут быть любые child-блоки: image, heading, paragraph, list, buttons, quote, columns
- Каждый блок: `<div class="wp-block-{name} ...">` — класс ДОЛЖЕН совпадать с ожидаемым Gutenberg
- Grid layout: `<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->`
- Cover блок: полный HTML (background span + inner-container div) — см. шаблон ниже

### Шаг 2 — Pipe-запуск

```bash
cat /path/to/script.php | ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  'docker exec -i wp-demo php'
```

### Шаг 3 — Прочитать контент обратно

```bash
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  'docker exec wp-demo php -r "require \"/var/www/html/wp-load.php\"; echo get_post(NEW_ID)->post_content;"'
```

Проверь, что все `<!-- wp:... -->` комментарии сохранились — WordPress не удаляет и не переписывает их при `wp_insert_post()`.

### Шаг 4 — Проверить в редакторе (необязательно, но наглядно)

1. Сбросить пароль админа: `docker exec wp-demo wp --allow-root user update 1 --user_pass=test1234`
2. Зайти в редактор: `http://site/wp-admin/post.php?post=NEW_ID&action=edit`
3. Сделать скриншот: `browser_vision(question="Покажи редактор — видны ли предупреждения Invalid block?")`
4. **Сменить пароль обратно** после проверки!

## Известно-работающая структура блока Group (card) с разным содержимым

### Карточка с изображением (image + heading + paragraph + buttons)

```html
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:image {"sizeSlug":"medium","linkDestination":"none"} -->
<figure class="wp-block-image size-medium"><img src="http://site/wp-content/uploads/2025/01/placeholder.png" alt="alt text"/></figure>
<!-- /wp:image -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Заголовок</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Текст карточки.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Кнопка</a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->
```

### Карточка со списком (heading + list + paragraph)

```html
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Заголовок</h3>
<!-- /wp:heading -->
<!-- wp:list -->
<ul class="wp-block-list">
<li>Пункт 1</li>
<li>Пункт 2</li>
</ul>
<!-- /wp:list -->
<!-- wp:paragraph -->
<p>Текст после списка.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
```

### Карточка с цитатой (quote + cite)

```html
<!-- wp:group {"className":"card",...} -->
<div class="wp-block-group card ...">
<!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Цитата</h3><!-- /wp:heading -->
<!-- wp:quote -->
<blockquote class="wp-block-quote"><p>Текст цитаты.</p><cite>— Автор</cite></blockquote>
<!-- /wp:quote -->
</div>
<!-- /wp:group -->
```

### Карточка с columns (columns внутри card)

```html
<!-- wp:group {"className":"card",...} -->
<div class="wp-block-group card ...">
<!-- wp:columns -->
<div class="wp-block-columns">
<!-- wp:column --><div class="wp-block-column"><!-- wp:paragraph --><p>Кол 1</p><!-- /wp:paragraph --></div><!-- /wp:column -->
<!-- wp:column --><div class="wp-block-column"><!-- wp:paragraph --><p>Кол 2</p><!-- /wp:paragraph --></div><!-- /wp:column -->
</div>
<!-- /wp:columns -->
<!-- wp:paragraph --><p>Текст после columns.</p><!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
```

## Полный шаблон страницы (PHP-скрипт для pipe)

```php
<?php
require "/var/www/html/wp-load.php";
$content = <<<HTML
<!-- wp:group {"align":"full","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}},"backgroundColor":"brand-darker"} -->
<div class="wp-block-group alignfull has-brand-darker-background-color has-background" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading {"textAlign":"center"} -->
<h2 class="wp-block-heading has-text-align-center">Тестовый грид — карточки</h2>
<!-- /wp:heading -->

<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group">
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Карточка 1</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Только текст.</p><!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
HTML;

$id = wp_insert_post(wp_slash([
    "post_title"   => "ТЕСТ — проверка валидности блоков",
    "post_content" => $content,
    "post_status"  => "publish",
    "post_type"    => "page",
    "post_author"  => 1,
]));
echo $id ? "OK: $id\n" : "FAIL\n";
```

## Что проверяет тестовая страница

| Блок | Что проверяется |
|------|-----------------|
| Group (grid) | Grid layout с columnCount — распознаётся как Block: Grid |
| Group (card) | Вложенные group с className, backgroundColor, padding |
| Image | `wp:image` внутри group — HTML figure с img |
| Heading | `wp:heading` с level 2/3 |
| Paragraph | `wp:paragraph` с форматированием (bold, italic, link) |
| List | `wp:list` с `wp:list-item` |
| Buttons | `wp:buttons` + `wp:button` |
| Quote | `wp:quote` + cite |
| Columns | `wp:columns` + `wp:column` внутри group |
| Cover | (опционально) `wp:cover` с overlay, dimRatio, inner-container |
