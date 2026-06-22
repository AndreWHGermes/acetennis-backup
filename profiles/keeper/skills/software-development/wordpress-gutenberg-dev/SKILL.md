---
name: wordpress-gutenberg-dev
description: "WordPress темы и Gutenberg-блоки: от установки до кастомных блоков"
version: 1.0.0
author: Hermes Agent
platforms: [linux]
metadata:
  hermes:
    tags: [wordpress, gutenberg, blocks, theme, php, javascript]
---

# WordPress Gutenberg-разработка

Создание сайтов на WordPress с кастомными темами и Gutenberg-блоками.

## Установка WordPress с нуля

```bash
# 1. Создать БД
sudo mysql -e "CREATE DATABASE IF NOT EXISTS db_name CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'db_user'@'localhost' IDENTIFIED BY 'db_pass';"
sudo mysql -e "GRANT ALL PRIVILEGES ON db_name.* TO 'db_user'@'localhost'; FLUSH PRIVILEGES;"

# 2. Скачать WP + конфиг
sudo -u www-data wp core download --locale=ru_RU
sudo -u www-data wp config create --dbname=db_name --dbuser=db_user --dbpass=db_pass --locale=ru_RU

# 3. Установить
sudo -u www-data wp core install --url="http://domain" --title="Title" --admin_user=admin --admin_password="pass" --admin_email=email

# 4. Настроить
sudo -u www-data wp rewrite structure '/%postname%/'
sudo -u www-data wp option update show_on_front page
sudo -u www-data wp option update page_on_front <page_id>
```

## Кастомная тема

Минимальная структура темы:
```
wp-content/themes/theme-name/
├── style.css          # Обязателен, содержит заголовок темы
├── index.php          # Главный шаблон (the_content для Gutenberg)
├── header.php         # Шапка (<head>, хедер, меню)
├── footer.php         # Подвал (футер, wp_footer())
├── functions.php      # Регистрация меню, support, блоков
└── blocks/            # Кастомные Gutenberg-блоки
    └── block-name/
        ├── block.json
        ├── index.js
        ├── style.css
        └── render.php
```

**ВАЖНО:** `style.css` должен быть записан ПЕРВЫМ файлом — без него WordPress не видит тему.

## Gutenberg-контент (правила пользователя)

- **Только стандартные блоки Гутенберга.** НИКАКИХ `wp:html` блоков.
- Стандартные блоки: `wp:group`, `wp:cover`, `wp:columns`/`wp:column`, `wp:heading`, `wp:paragraph`, `wp:list`, `wp:buttons`, `wp:button`, `wp:image`, `wp:spacer`, `wp:separator`, `wp:details` (FAQ), `wp:gallery`.
- `wp:columns` — основной способ создания сеток. Конфигурируется визуально.
- Иконки/эмодзи внутри `wp:image` — использовать `data:image/svg+xml` как src.
- FAQ-секции — использовать нативный `wp:details`.
- **index.php** должен выводить `the_content()` для всех типов страниц (включая front-page).

### Пример index.php для Gutenberg:
```php
<?php get_header(); ?>
<main>
<?php if (have_posts()): while(have_posts()): the_post(); ?>
  <div class="entry-content"><?php the_content(); ?></div>
<?php endwhile; endif; ?>
</main>
<?php get_footer(); ?>
```

## Кастомные Gutenberg-блоки (block.json + PHP render + JS editor)

### Структура блока

```
blocks/card/
├── block.json    # Метаданные блока
├── index.js      # Редактор (vanilla JS, wp.blocks API)
├── style.css     # Стили фронтенда
└── render.php    # Серверный рендеринг
```

### block.json
```json
{
  "apiVersion": 2,
  "name": "robodog/block-name",
  "title": "Название блока",
  "category": "design",
  "icon": "screenoptions",
  "attributes": { ... },
  "supports": { ... },
  "editorScript": "file:./index.js",
  "style": "file:./style.css",
  "render": "render.php"
}
```

### Регистрация в functions.php
```php
add_action('init', function() {
    register_block_type(__DIR__ . '/blocks/block-name');
});
```

### JS-редактор (vanilla JS, без сборки)

Использовать глобальный `wp` объект:
```javascript
(function(wp) {
    var el = wp.element.createElement;
    var InspectorControls = wp.blockEditor.InspectorControls;
    var useBlockProps = wp.blockEditor.useBlockProps;
    var InnerBlocks = wp.blockEditor.InnerBlocks;
    var PanelBody = wp.components.PanelBody;
    var TextControl = wp.components.TextControl;
    var MediaUpload = wp.blockEditor.MediaUpload;
    var wpData = wp.data;
    
    wp.blocks.registerBlockType('robodog/block-name', {
        title: 'Название',
        icon: 'screenoptions',
        category: 'design',
        attributes: { ... },
        edit: function(props) { ... },
        save: function() { return null; } // dynamic block
    });
})(window.wp);
```

**Правило:** `save` возвращает `null` для динамических блоков (рендер через PHP).

### Render.php
```php
<?php
$attr1 = $attributes['attr1'] ?? '';
$className = $attributes['className'] ?? '';
$content = $content; // InnerBlocks content
?>
<div class="robodog-block <?php echo esc_attr($className); ?>">
  <!-- HTML разметка -->
</div>
```

## Гамбургер-меню

```html
<button class="hamburger" aria-label="Меню" aria-expanded="false">
  <span></span><span></span><span></span>
</button>
<nav class="main-nav">
  <?php wp_nav_menu(['theme_location'=>'primary']); ?>
</nav>
```

CSS:
- На десктопе: `.main-nav{display:flex}`, `.hamburger{display:none}`
- На мобильных: `.hamburger{display:flex}`, `.main-nav{position:fixed;right:-100%; ... transition}`
- `.main-nav.open{right:0}` — выезжает справа
- Анимация гамбургера в крестик через трансформирование span'ов

JS:
```javascript
document.addEventListener('DOMContentLoaded',function(){
  var h=document.querySelector('.hamburger'),n=document.querySelector('.main-nav');
  h.addEventListener('click',function(){
    var o=n.classList.toggle('open');
    h.setAttribute('aria-expanded',o);
    h.classList.toggle('active');
    document.body.style.overflow=o?'hidden':'';
  });
  // close on outside click
  document.addEventListener('click',function(e){
    if(!n.contains(e.target)&&!h.contains(e.target)&&n.classList.contains('open')){
      n.classList.remove('open');h.classList.remove('active');document.body.style.overflow='';
    }
  });
});
```

## Yoast SEO через WP-CLI

```bash
# Установка
sudo -u www-data wp plugin install wordpress-seo --activate

# Установка meta для страниц
sudo -u www-data wp post meta update <page_id> _yoast_wpseo_title 'Title'
sudo -u www-data wp post meta update <page_id> _yoast_wpseo_metadesc 'Description'

# Главная через filters в functions.php
add_filter('wpseo_title', function($title) {
    if (is_front_page()) return 'Кастомный title для главной';
    return $title;
});
add_filter('wpseo_metadesc', function($desc) {
    if (is_front_page()) return 'Кастомное описание для главной';
    return $desc;
});
```

## Прокси через Caddy

Для разработки — Caddy-прокси к WordPress по порту:
```caddy
http://domain:8085 {
    reverse_proxy container_ip:8777
}
```

С WordPress в контейнере и Caddy на хосте — IP контейнера можно получить через `hostname -I`.

## Pitfalls

1. **siteurl vs home:** При смене URL обновлять ОБЕ опции в БД. Иначе — циклические редиректы.
2. **wp:html blocks:** Пользователь НЕ принимает `wp:html` блоки. Весь контент — только стандартные блоки Гутенберга.
3. **Файлы на сервере:** /var/www/robodog/ доступен только через sudo. Использовать `echo "...base64..." | base64 -d | sudo tee` для записи.
4. **WP-CLI через stdin:** `--post_content=/dev/stdin` может не сработать. Лучше передавать через аргумент или heredoc.
5. **Gutenberg block registration:** `register_block_type()` с block.json требует правильные относительные пути. `render` в block.json указывается как `"render": "render.php"` (относительно папки блока).
6. **Dynamic vs Static blocks:** Если блок использует `save: function() { return null; }` и PHP render — это динамический блок. Всегда проверять что WordPress находит render.php.

## Related skills

- `wordpress-manager` — управление WordPress: публикация, плагины, общая настройка
- `excalibur-blog` — контент-завод для SEO-статей через WordPress
