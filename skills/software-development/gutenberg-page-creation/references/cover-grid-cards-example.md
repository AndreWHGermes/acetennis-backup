# Cover → Grid → Cards — проверенный рабочий шаблон

**Post ID:** 68 на wp-demo (http://91.132.57.16:8095/?page_id=68)
**Дата создания:** 11 July 2026

## Структура

```
cover (overlayColor: brand-darker, isUserOverlayColor: true, layout: constrained)
  └─ group (align: wide, padding: top=bottom=40px)
       ├─ heading (textAlign: center) — заголовок секции
       ├─ paragraph (align: center) — подзаголовок
       └─ group (layout: grid, columnCount: 3)
            ├─ group (card, padding: 20px, bg: base) — карточка 1
            │    ├─ image (sizeSlug: medium)
            │    ├─ heading (level: 3)
            │    ├─ paragraph
            │    └─ buttons → button
            ├─ group (card, ...) — карточка 2
            │    ├─ heading (level: 3)
            │    ├─ list (core/list)
            │    └─ paragraph
            ├─ group (card, ...) — карточка 3
            │    ├─ heading (level: 3)
            │    ├─ paragraph
            │    └─ quote (blockquote + cite)
            └─ ... (до 6 карточек, грид сам распределяет)
```

## Разметка (post_content)

```html
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-100 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading {"textAlign":"center"} -->
<h2 class="wp-block-heading has-text-align-center">Тестовый грид с карточками</h2>
<!-- /wp:heading -->
<!-- wp:paragraph {"align":"center"} -->
<p class="has-text-align-center">Внутри cover → group → grid → card</p>
<!-- /wp:paragraph -->
<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group">
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:image {"sizeSlug":"medium","linkDestination":"none"} -->
<figure class="wp-block-image size-medium"><img src="http://91.132.57.16:8095/wp-content/uploads/2025/01/placeholder.png" alt="img"/></figure>
<!-- /wp:image -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Изображение + кнопка</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Картинка, заголовок, текст и кнопка внутри карточки.</p>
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
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Список</h3>
<!-- /wp:heading -->
<!-- wp:list -->
<ul class="wp-block-list"><li>Пункт один</li><li>Пункт два</li><li>Пункт три</li></ul>
<!-- /wp:list -->
<!-- wp:paragraph -->
<p>Текст после списка.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Текст + цитата</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Обычный <strong>жирный</strong> и <em>курсив</em> текст.</p>
<!-- /wp:paragraph -->
<!-- wp:quote -->
<blockquote class="wp-block-quote"><p>Цитата внутри карточки.</p><cite>Автор</cite></blockquote>
<!-- /wp:quote -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->
```

## Что проверено

| Блок | Валидность | Примечание |
|------|-----------|------------|
| cover | ✅ | background span обязателен при overlayColor |
| group (wide) | ✅ | padding-top/bottom в атрибутах + в HTML |
| heading (center) | ✅ | textAlign в атрибутах |
| group (grid, 3col) | ✅ | columnCount=3, HTML-классов is-layout-grid НЕТ |
| group (card, padding, bg) | ✅ | padding в style, backgroundColor=base |
| image | ✅ | sizeSlug=medium, linkDestination=none |
| list | ✅ | класс wp-block-list на ul |
| buttons + button | ✅ | без is-content-justification-center |
| quote | ✅ | blockquote + cite |

## PHP-скрипт для создания

```php
<?php
require "/var/www/html/wp-load.php";

$post_content = "..."; // разметка выше

$post_id = wp_insert_post(wp_slash(array(
    "post_title"   => "Заголовок страницы",
    "post_content" => $post_content,
    "post_status"  => "publish",
    "post_type"    => "page",
    "post_author"  => 1
)));

if (is_wp_error($post_id)) {
    echo "ERROR: " . $post_id->get_error_message() . "\n";
} else {
    echo "OK: Post ID = " . $post_id . "\n";
}
```

**Запуск:** `cat script.php | ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "docker exec -i wp-demo php"`

## Админ-пароль (сброс через wp-cli)

```bash
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec wp-demo wp --allow-root user update admin --user_pass=новыйпароль"
```
