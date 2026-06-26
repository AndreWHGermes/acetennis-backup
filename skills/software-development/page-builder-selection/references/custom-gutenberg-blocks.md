# Кастомные Gutenberg-блоки: BM Card, BM Slider, BM Tooltip (Details)

## Три подхода (упорядочено по сложности)

| Подход | npm/build? | InnerBlocks? | Видно в редакторе? | Когда использовать |
|--------|-----------|-------------|-------------------|-------------------|
| ① Чистый PHP (block.json + render.php) | Нет | Нет | Плейсхолдер | Простые блоки: дата, копирайт, заглушка |
| ② Гибрид: block.json + render.php + JS edit | sass | Да | Полностью | Блоки с InnerBlocks, визуальный редактор, PHP на фронте |
| ③ Чистый JS (JS edit + JS save) | Да | Да | Полностью | Статичные блоки без динамики |

**Золотое правило:** есть InnerBlocks → подход ② или ③. Часто меняется вёрстка → ② (render.php). Ничего сложного → ①.

## Современная структура плагина (block.json + render.php)

```
bm-blocks/
├── bm-blocks.php                 # Главный файл плагина
├── blocks/
│   ├── card/
│   │   ├── block.json            # метаданные
│   │   └── render.php            # фронт-рендер
│   ├── slider/
│   │   ├── block.json
│   │   ├── render.php
│   │   └── slider-init.js        # инициализация Splide
│   └── tooltip/
│       ├── block.json
│       └── render.php
├── build/                        # скомпилированные JS + CSS
│   ├── card/index.js + style-index.css
│   ├── slider/index.js + style-index.css
│   └── tooltip/index.js + style-index.css
├── src/                          # исходники JS + SCSS
├── build-scripts.js              # только sass для CSS (JS копируется как есть)
└── package.json                  # только sass (не wp-scripts!)
```

## bm-blocks.php (главный файл)

```php
function bm_blocks_register() {
    $blocks = [__DIR__ . '/blocks/card', __DIR__ . '/blocks/slider', __DIR__ . '/blocks/tooltip'];
    foreach ($blocks as $block) { register_block_type($block); }
}
add_action('init', 'bm_blocks_register');
```

## block.json (Card)

```json
{
    "apiVersion": 3, "name": "bm/card", "title": "BM Card",
    "category": "design", "icon": "cover-image",
    "attributes": {
        "imageMode": { "type": "string", "default": "top" },
        "imageUrl": { "type": "string", "default": "" },
        "imageId": { "type": "number", "default": 0 },
        "borderWidth": { "type": "number", "default": 0 },
        "borderColor": { "type": "string", "default": "" },
        "borderRadius": { "type": "number", "default": 8 },
        "shadow": { "type": "boolean", "default": false },
        "overlayOpacity": { "type": "number", "default": 50 }
    },
    "editorScript": "file:../../build/card/index.js",
    "style": "file:../../build/card/style-index.css",
    "render": "file:./render.php"
}
```

Поле `render: "file:./render.php"` — WP сам вызывает этот шаблон для фронта.

## Редактор без npm/webpack (чистые wp.* глобалы)

Используем `wp.*` без сборщика JS. Только sass для CSS.

```js
(function () {
    var el = wp.element.createElement;
    var Fragment = wp.element.Fragment;
    var useBlockProps = wp.blockEditor.useBlockProps;
    var InspectorControls = wp.blockEditor.InspectorControls;
    var InnerBlocks = wp.blockEditor.InnerBlocks;
    var PanelBody = wp.components.PanelBody;
    var SelectControl = wp.components.SelectControl;

    wp.blocks.registerBlockType('bm/my-block', {
        title: 'BM My Block', icon: 'smiley', category: 'design',
        attributes: { mode: { type: 'string', default: 'a' } },
        edit: function(props) {
            return el(Fragment, null,
                el(InspectorControls, null,
                    el(PanelBody, { title: 'Настройки' },
                        el(SelectControl, { label: 'Режим', value: props.attributes.mode,
                            options: [{ label: 'A', value: 'a' }],
                            onChange: function(v) { props.setAttributes({ mode: v }); }
                        })
                    )
                ),
                el('div', useBlockProps(),
                    el(InnerBlocks, { template: [['core/heading', { level: 3, placeholder: 'Заголовок' }]] })
                )
            );
        },
        save: function() { return null; },
    });
})();
```

**save: null** — динамический блок, рендер через render.php.

## Сборка (build-scripts.js)

```js
const sass = require('sass'), fs = require('fs');
['card','slider','tooltip'].forEach(function(block) {
    // JS копируется как есть (нет импортов)
    fs.copyFileSync('src/'+block+'/index.js', 'build/'+block+'/index.js');
    // SCSS → CSS
    var r = sass.compile('src/'+block+'/style.scss', { style: 'compressed' });
    fs.writeFileSync('build/'+block+'/style-index.css', r.css);
});
```

package.json: `{ "devDependencies": { "sass": "^1.80.0" } }` — 2 пакета, 21 сек установки.

## Детальные требования к блокам (от Фёдора, 26.06.2026)

### BM Card — 3 режима изображения

| Режим | data-image-mode | Поведение |
|-------|----------------|-----------|
| Изображение сверху | top | Картинка 200px height, object-fit cover, скругление сверху |
| Фон: градиент снизу | bg-bottom | Картинка на весь фон. Градиент linear-gradient(0deg, rgba(0,0,0,0.7)→transparent). Контент прижат к низу, min-height 300px, padding-top 100px |
| Фон: градиент слева | bg-left | Картинка на весь фон. Градиент linear-gradient(90deg, rgba(0,0,0,0.7)→transparent 70%). Контент 70% слева |

Атрибуты: borderWidth/borderColor (рамка), borderRadius (скругление), shadow (чекбокс), overlayOpacity (10-100%).

### BM Slider

Splide.js. Responsive: desktop/tablet(1024px)/mobile(640px) perPage. Gap, autoplay+speed, arrows, dots, loop. InnerBlocks — любые блоки. На фронте data-splide JSON атрибут. Splide CSS/JS только при has_block('bm/slider').

### BM Tooltip / Details

Two modes: Details (details/summary, раскрывашка) и Tooltip (всплывающая подсказка при клике). summary текст, open boolean, tooltipMode boolean. InnerBlocks внутри.

## Питфоллы деплоя

### 1. Права после tar
`tar` сохраняет uid 10000 → WordPress (www-data) не читает. После каждого деплоя:
```bash
docker exec wp-demo chmod -R 755 /var/www/html/wp-content/plugins/bm-blocks
docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/plugins/bm-blocks
```

### 2. editorScript путь
`"editorScript": "file:../../build/card/index.js"` — относительно block.json.
Если блоки не появились в редакторе:
```js
// console браузера
document.querySelectorAll('script[src*="bm-blocks"]').length  // > 0
wp.blocks.getBlockTypes().filter(b => b.name.startsWith('bm/'))
```

### 3. wp-scripts слишком тяжёлый
500+ зависимостей, на сервере виснет 2+ мин. Замена: sass (2 пакета, 21 сек).

### 4. Splide подключать только при has_block
```php
if (has_block('bm/slider')) {
    wp_enqueue_style('splide', ...);
    wp_enqueue_script('splide', ...);
}
```
