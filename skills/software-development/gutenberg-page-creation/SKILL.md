---
name: gutenberg-page-creation
title: Создание страниц с валидными Gutenberg-блоками через PHP
category: software-development
description: Правила и шаблоны для генерации Gutenberg-валидного контента через PHP (wp_insert_post), чтобы блоки не были "невалидными" в редакторе.
triggers:
  - "создать страницу с Gutenberg блоками"
  - "генерация контента для WordPress"
  - "валидные блоки Gutenberg"
  - "wp_insert_post gutenberg"
---

# Gutenberg Page Creation — Правила валидных блоков

## 🔑 Доступ

Контейнер `wp-demo`, хост `91.132.57.16`, порт `8095`. SSH через `~/.ssh/id_ed25519`:

```bash
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 "docker exec wp-demo php /path/to/script.php"
```

## 🚫 Что вызывает "невалидный блок" в редакторе

Gutenberg сравнивает HTML между `<!-- wp:blockname {...} -->` и `<!-- /wp:blockname -->` с тем, что возвращает `save()` функция блока. Несовпадение → блок невалиден.

## ✅ Правила для PHP-генерации

### 1. Пробел перед `-->`

**Обязательно** — без пробела блоки парсятся как freeform:

```php
// ❌ Невалидно
"<!-- wp:group {...}-->"
// ✅ Валидно
"<!-- wp:group {...} -->"
```

### 2. Style-атрибуты (padding, margin) — ВКЛЮЧАТЬ в saved HTML

WP JS `useBlockProps.save()` **добавляет** inline-стили для `spacing.padding` в saved HTML. PHP `get_block_wrapper_attributes()` их НЕ добавляет — это разные функции. Для валидности в редакторе стили ДОЛЖНЫ быть в HTML, если они есть в атрибутах:

```php
<!-- wp:group {"align":"full","style":{"spacing":{"padding":{"top":"60px","bottom":"60px"}}}} -->
<div class="wp-block-group alignfull" style="padding-top:60px;padding-bottom:60px">
<!-- ✅ Валидно — стили в атрибутах + в HTML совпадают с save() -->
```

### 3. Align → CSS класс

`align: wide/full` превращается в класс `alignwide`/`alignfull`:

```php
if (!empty($attrs['align'])) $classes .= ' align' . $attrs['align'];
```

### 4. Heading — класс `wp-block-heading`

`core/heading` **статический** (!is_dynamic) — требует `wp-block-heading`:

```php
// ✅ Всегда
"<h{$level} class=\"wp-block-heading" . ($cn ? " {$cn}" : "") . "\">{$text}</h{$level}>"
```

### 5. List — класс `wp-block-list`

`core/list` — требует `wp-block-list` на `<ul>`:

```php
"<ul class=\"wp-block-list\"><li>...</li></ul>"
```

### 6. Group — без `is-layout-grid`/`wp-container-*`

Эти классы добавляются PHP при рендеринге, в saved HTML их НЕТ:

```php
// ❌ Невалидно
<div class="wp-block-group is-layout-grid">
// ✅ Валидно
<div class="wp-block-group">
```

### 7. Buttons — без классов центрирования

`core/buttons` сохраняет только `wp-block-buttons`, `is-content-justification-center` добавляется PHP:

```php
// ❌ Невалидно
<div class="wp-block-buttons is-content-justification-center">
// ✅ Валидно
<div class="wp-block-buttons">
```

### 8. `wp_slash()` — НЕ нужен

`wp_insert_post()` сам обрабатывает экранирование. Двойное экранирование ломает JSON в атрибутах:

```php
// ❌ Невалидно
wp_insert_post(['post_content' => wp_slash($content)]);
// ✅ Валидно
wp_insert_post(['post_content' => $content]);
```

### 9. Void-блоки (self-closing)

Для блоков с `save: null` (dynamic) содержимое между маркерами не валидируется, но должно быть корректным HTML.

Блоки:
| Блок | Динамический? | Валидируется? |
|------|--------------|---------------|
| `core/group` | нет | ✅ да |
| `core/heading` | нет | ✅ да |
| `core/paragraph` | нет | ✅ да |
| `core/list` | нет | ✅ да |
| `core/buttons` | нет | ✅ да |
| `core/button` | да (render: PHP) | ❌ нет |
| `core/quote` | нет | ✅ да |
| `core/cover` | нет | ✅ да |
| `core/accordion` | да | ❌ нет |
| `core/accordion-item` | да | ❌ нет |
| `core/accordion-heading` | нет | ✅ да |
| `core/accordion-panel` | нет | ✅ да |

## 📦 Cover-блоки как контейнеры секций

Страницы в этом проекте строятся так: **каждая секция обёрнута в `core/cover`**. Cover даёт фон, оверлей, parallax. Внутри cover — группа с контентом.

### ⚠️ Обязательно: background span при overlayColor

Когда у cover есть `overlayColor` (даже без `url`), Gutenberg's `save()` **обязательно** добавляет `<span>` с фоном оверлея. Без него блок будет невалидным!

```html
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover">
  <span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span>
  <div class="wp-block-cover__inner-container">
    <!-- wp:group {"align":"wide"} -->
    <div class="wp-block-group alignwide"><!-- контент секции --></div>
    <!-- /wp:group -->
  </div>
</div>
<!-- /wp:cover -->
```

### Правила для cover:

1. **Background span обязателен** при `overlayColor`. Спан вставляется сразу после `<div class="wp-block-cover">`, перед `wp-block-cover__inner-container`.
2. **Атрибуты:** `overlayColor` (slug цвета), `isUserOverlayColor: true` (обязательно), `layout.type: "constrained"`.
3. **dimRatio** — если `overlayColor` есть, а `url` нет — дефолт 100 (полное затемнение). Если не указать в JSON, Gutenberg использует 100.
4. **Dim class:** `has-background-dim-{N}` где N = `round(dimRatio / 10)`. Порядок: `has-background-dim-5` ПЕРЕД `has-background-dim`. Пример: dimRatio=50 → `<span ... class="... has-background-dim-5 has-background-dim">`.
5. **url** (фоновая картинка) — опционально. Если есть url + dimRatio + overlayColor — спан тоже обязателен.
6. **Без overlayColor** (чистый фон через CSS/url) — спан НЕ нужен.

### dimRatio mismatch — главная причина невалидности cover-блоков

**Симптом:** Cover-блок показывает "Этот блок содержит неожиданное или недействительное содержимое. Нажмите для восстановления." Нажатие "Исправить" восстанавливает блок.

**Причина:** Gutenberg сравнивает атрибут `dimRatio` из block-комментария с CSS-классом в HTML (`has-background-dim-{N}`). Если атрибут не указан в JSON, используется **дефолт 100**. А в HTML указан `has-background-dim-10` — mismatch.

Атрибуты без `source` в `block.json` (как `dimRatio`) хранятся только в JSON-комментарии. Но они дублируются в CSS-классах HTML — и должны совпадать с тем, что написано в комментарии.

**Диагностика:**
```php
$c = get_post(ID)->post_content;
preg_match_all('/<!-- wp:cover ({.*?}) -->/s', $c, $m);
foreach ($m[1] as $i => $attrs_json) {
    $a = json_decode($attrs_json, true);
    $pos = strpos($c, $m[0][$i]);
    preg_match('/has-background-dim-(\d+)/', substr($c, $pos, 300), $dm);
    $html_dim = $dm[1] ?? '?';
    $attr_dim = $a['dimRatio'] ?? '(default 100)';
    echo "Cover $i: attr dimRatio=$attr_dim HTML dim=$html_dim " . (($attr_dim == $html_dim || ($attr_dim === '(default 100)' && $html_dim == 100)) ? 'OK' : 'MISMATCH') . "\n";
}
```

**Фиксы:**

*Если dimRatio в атрибутах не указан (используется дефолт 100), а в HTML has-background-dim-10:*
```php
$attrs['dimRatio'] = 10; // ДОЛЖЕН совпадать с has-background-dim-{N}
```

*Если dimRatio уже указан в атрибутах (например, 10), но HTML has-background-dim-100:*
```php
$c = str_replace('has-background-dim-100', 'has-background-dim-10', $c);
// и наоборот
```

**Правило:** Если cover-блок использует `overlayColor` (не `url`), всегда явно указывай `dimRatio` в JSON:
```json
<!-- wp:cover {"overlayColor":"brand-darker","dimRatio":10,"isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
```

Для однородности проставлять `dimRatio` на всех cover-блоках страницы — и на тех, где dim=100 (`"dimRatio":100`), и на тех, где dim=10 (`"dimRatio":10`). Это исключает неявную зависимость от дефолтного значения.

### 📂 Accordion (FAQ, раскрывающиеся списки)

Использовать нативные блоки WP 7.0.1, **не `core/details`** (details — для тултипов/подсказок).

#### 🚨 `supports.interactivity: true` — ALL accordion blocks need `data-wp-interactive`

**Все 4 блока** (`core/accordion`, `core/accordion-item`, `core/accordion-heading`, `core/accordion-panel`) имеют `supports.interactivity: true` в `block.json`.

Это значит, что `useBlockProps.save()` **добавляет** `data-wp-interactive="{block-name}"` в HTML-обёртку каждого блока.

**Если `data-wp-interactive` отсутствует в сохранённом HTML — Gutenberg показывает блок как невалидный.**

> **Важно:** `data-wp-interactive` добавляется `save()` — это **не** атрибут render_callback. Он должен быть в saved post_content. При создании через `createBlock()` он добавляется автоматически.

#### 🚨 Критически: accordion-heading — СТАТИЧЕСКИЙ блок (валидируется)

`core/accordion-heading` имеет `render_callback: no` — блок НЕ динамический. Gutenberg сравнивает HTML между `<!-- wp:accordion-heading -->` и `<!-- /wp:accordion-heading -->` с тем, что возвращает `save()` функция. Несовпадение → **"This block contains unexpected or invalid content"**.

**save() функция `core/accordion-heading` ожидает:**
```html
<div class="wp-block-accordion-heading">
  <button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-N">
    <span class="wp-block-accordion-heading__toggle-title">Вопрос</span>
  </button>
</div>
```

Атрибут `title` (rich-text) читается из `.wp-block-accordion-heading__toggle-title`. 
Атрибут `level` определяет уровень, но тег заголовка в save() не используется — обёртка через `<button>` + `<span>`.

**❌ НЕВАЛИДНО (вызывает "исправить блок"):**
```html
<!-- wp:accordion-heading {"title":"Вопрос","level":3} -->
<h3 class="wp-block-accordion-heading">Вопрос</h3>
<!-- /wp:accordion-heading -->
```

**✅ ВАЛИДНАЯ СТРУКТУРА:**
```html
<!-- wp:accordion {"autoclose":true} -->
<div class="wp-block-accordion">
  <!-- wp:accordion-item -->
  <div class="wp-block-accordion-item">
    <!-- wp:accordion-heading {"title":"Вопрос","level":3} -->
    <div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-1"><span class="wp-block-accordion-heading__toggle-title">Вопрос</span></button></div>
    <!-- /wp:accordion-heading -->
    <!-- wp:accordion-panel -->
    <div class="wp-block-accordion-panel"><!-- wp:paragraph -->
      <p>Ответ</p>
    <!-- /wp:paragraph --></div>
    <!-- /wp:accordion-panel -->
  </div>
  <!-- /wp:accordion-item -->
</div>
<!-- /wp:accordion -->
```

Accordion-heading: атрибуты `title` (текст в __toggle-title), `level` (h2-h6, определяет aria-level), `showIcon`.

## 🧰 Функции-помощники (шаблон)

```php
function _h($s) { return htmlspecialchars($s, ENT_QUOTES | ENT_HTML5, 'UTF-8'); }

function blk($name, $attrs = [], $html = '') {
    $json = $attrs ? ' ' . json_encode($attrs, JSON_UNESCAPED_UNICODE) : '';
    return "<!-- wp:{$name}{$json} -->{$html}<!-- /wp:{$name} -->\n";
}

function g($attrs, $inner) {
    $classes = 'wp-block-group';
    if (!empty($attrs['className'])) $classes .= ' ' . $attrs['className'];
    if (!empty($attrs['align'])) $classes .= ' align' . $attrs['align'];
    // NOTE: style.spacing.padding — сохраняется через useBlockProps.save(),
    // поэтому ДОЛЖЕН быть в атрибутах блока (style -> spacing -> padding)
    $json = json_encode($attrs, JSON_UNESCAPED_UNICODE);
    return "<!-- wp:group {$json} -->\n<div class=\"{$classes}\">{$inner}</div>\n<!-- /wp:group -->\n";
}

function h($text, $level = 2, $cn = '') {
    $a = $level !== 2 ? ['level' => $level] : [];
    if ($cn) $a['className'] = $cn;
    $cls = 'wp-block-heading' . ($cn ? " {$cn}" : '');
    $t = _h($text);
    return blk('heading', $a, "<h{$level} class=\"{$cls}\">{$t}</h{$level}>");
}

function p($text, $cn = '') {
    $a = $cn ? ['className' => $cn] : [];
    $cls = $cn ? " class=\"{$cn}\"" : '';
    return blk('paragraph', $a, "<p{$cls}>" . _h($text) . "</p>");
}

function ul($items) {
    $lis = '';
    foreach ($items as $i) $lis .= "<li>" . _h($i) . "</li>";
    return blk('list', [], "<ul class=\"wp-block-list\">{$lis}</ul>");
}

function btn($text) {
    $t = _h($text);
    return "<!-- wp:buttons {\"layout\":{\"type\":\"flex\",\"justifyContent\":\"center\"}} -->\n"
        . "<div class=\"wp-block-buttons\"><!-- wp:button -->"
        . "<div class=\"wp-block-button\"><a class=\"wp-block-button__link wp-element-button\" href=\"#\">{$t}</a></div>"
        . "<!-- /wp:button --></div>\n<!-- /wp:buttons -->\n";
}

// cover: wraps content in core/cover with overlay. dimRatio=100 when only overlayColor (no url).
function cv($inner, $overlay = 'brand-darker', $dim = 100, $url = '') {
    $attrs = ['overlayColor' => $overlay, 'isUserOverlayColor' => true, 'layout' => ['type' => 'constrained']];
    if ($url) $attrs['url'] = $url;
    if (!$url) $attrs['dimRatio'] = $dim; // include dimRatio only when no url (defaults to 100)
    if ($url && $dim > 0) $attrs['dimRatio'] = $dim; // also include when url+dim
    
    $dim_class = $dim > 0 ? round($dim / 10) : 0;
    $dim_html = $dim > 0 ? " has-background-dim-{$dim_class} has-background-dim" : '';
    $bg = $url ? '' : ''; // no separate bg element for no-url case
    $html = "<div class=\"wp-block-cover\">"
        . "<span aria-hidden=\"true\" class=\"wp-block-cover__background has-{$overlay}-background-color{$dim_html}\"></span>"
        . ($url ? "<img class=\"wp-block-cover__image-background\" alt=\"\" src=\"{$url}\" style=\"object-position:50% 50%\"/>" : '')
        . "<div class=\"wp-block-cover__inner-container\">{$inner}</div>"
        . "</div>";
    // NOTE: innerHTML must include the span. parse_blocks needs innerContent modified,
    // not innerHTML. When building raw HTML (not via parse_blocks), just construct the
    // HTML string directly inside the block comment. See cover example above.
    return blk('cover', $attrs, $html);
}
```

## 🔍 Проверка перед публикацией

### Reference: известный рабочий шаблон

Готовая разметка `cover → group(grid) → card` с 3 типами карточек — в `references/cover-grid-cards-example.md`. 
Post ID 68 на wp-demo — живой пример, протестированный в Gutenberg-редакторе без невалидных блоков.

### Parse → serialize round-trip

Если контент меняется при parse→serialize, блоки нестабильны:

```php
$blocks = parse_blocks($content);
$serialized = serialize_blocks($blocks);
if ($content !== $serialized) {
    echo "CONTENT CHANGES during round-trip — blocks unstable\n";
}
```

### Проверка named vs freeform

```php
$blocks = parse_blocks($content);
$named = 0; $free = 0;
foreach ($blocks as $b) {
    if ($b['blockName']) $named++; else $free++;
}
echo "Blocks: {$named} named, {$free} freeform\n";
```

Freeform-блоки с contentLen=0 (пустые строки между блоками) — нормально, игнорируются редактором. С contentLen > 0 — невалидный HTML без комментариев.

### Диагностика невалидных блоков

1. Проверить, динамический ли блок (`is_dynamic()`) — dynamic блоки не валидируются
2. Сверить атрибуты в JSON с HTML в saved content — HTML должен точно совпадать с `save()`
3. Проверить пропущенные классы: `wp-block-heading`, `wp-block-list`, `wp-block-quote`
4. **Cover blocks:** проверить наличие `<span class="wp-block-cover__background">` в innerHTML cover-блока, если есть `overlayColor` в атрибутах. Без спэна блок невалиден.
5. Проверить пробел перед `-->` в комментариях
6. **innerContent vs innerHTML:** `serialize_blocks()` использует `innerContent` для реконструкции HTML, не `innerHTML`. При модификации через `parse_blocks()` → `serialize_blocks()` нужно менять `innerContent`, а не `innerHTML`.
7. **Parse → serialize round-trip:** если `serialize_blocks(parse_blocks($content))` совпадает с `$content` — блоки стабильны. Но round-trip **не гарантирует** валидность в редакторе — save() может ожидать другую структуру HTML при тех же атрибутах.
8. **Autosave revision trap:** редактор может показывать autosave-ревизию, а не опубликованный пост. Если правки не помогают — проверить и удалить ревизии.
9. **`supports.interactivity: true` → `data-wp-interactive`:** если блок в `block.json` имеет `"interactivity": true`, `useBlockProps.save()` добавляет `data-wp-interactive="core/{block-name}"` к HTML-обёртке. Проверить наличие этого атрибута в saved HTML.

Подробнее о cover span: `references/cover-span-debug.md`.

### 🚨 Альтернативный подход: editor JS API (`wp.data`) вместо PHP

PHP-генерация (`wp_insert_post` + HTML-комментарии) — **хрупкий** подход. Даже с идеальной HTML-разметкой блок может оказаться invalid, потому что Gutenberg-парсер строже `parse_blocks()` на сервере.

**Единственный надёжный способ** — создавать блоки через `wp.blocks.createBlock()` + `wp.data.dispatch('core/block-editor').insertBlock()` в браузере.

Проверенная схема (25 блоков, 0 invalid): Cover (solid color) → heading + Group(layout.grid columnCount=3) → 3× BM Card + отдельный Group → heading + Accordion → 2× AccordionItem(AccordionHeading + AccordionPanel).

Созданная этим методом страница (post 92) прошла: сохранение → публикация → перезагрузка → 0 invalid.

**Когда использовать каждый подход:**
- Новая страница, есть доступ к редактору → `wp.data` в консоли браузера
- Массовое создание страниц (10+) → PHP `wp_insert_post` (но с проверкой)
- Редактирование существующей страницы → только через редактор / `wp.data`
- Миграция контента со старого сайта → PHP-скрипт + проверка round-trip

### 🔥 `core/grid` как зарегистрированный блок НЕ СУЩЕСТВУЕТ

В Gutenberg нет зарегистрированного блока `core/grid`. Сетка (grid) достигается через `core/group` с атрибутом `layout.type = 'grid'`. В редакторе такой Group блок отображается как "Block: Grid" (UI-метка), но в данных — это `core/group`. Попытка создать `core/grid` через `createBlock()` приведёт к `core/missing`.

### 🔥 `gbm-template/card` — кастомный блок-карточка

Кастомный блок `gbm-template/card` — контейнер для вложенных блоков (paragraph, heading, list, quote, image). Атрибуты: `variant` (string), `bgImageId`, `bgImageUrl`, `bgImageOverlay`, `bgImageOverlayColor`, `bgImageOverlayOpacity`.

### 🔥 `accordion-heading` — атрибут `title` (НЕ `content`)

`core/accordion-heading` использует атрибут `title` (rich-text), а НЕ `content`. Ошибка: `createBlock('core/accordion-heading', { content: 'Вопрос' })` — атрибута 'content' нет, title останется пустым. Правильно: `createBlock('core/accordion-heading', { title: 'Вопрос' })`.

### 🚨 Pitfall: `replaceBlock()` не сохраняет изменения

Использование `replaceBlock()` после того, как пост уже сохранён, может привести к потере контента при перезагрузке. Вместо этого создавай весь блок-дерево ДО первого save. Для изменения существующего блока используй `updateBlockAttributes()`.

### 🚨 Pitfall: REST API 401 на создание постов

**Симптом:** `curl` POST на `/wp-json/wp/v2/pages` с валидным Application Password возвращает `401: "Sorry, you are not allowed to create posts as this user."`

**Причина:** даже с корректным Application Password, у пользователя может не быть прав `edit_posts` через REST API. `wp_demo` контейнер настроен так, что REST API блокирует создание контента.

**Решение:** не использовать REST API для создания страниц. Использовать `wp_insert_post()` внутри PHP-скрипта, запускаемого через `docker exec`:

```php
require '/var/www/html/wp-load.php';

$post_id = wp_insert_post([
    'post_title'   => 'Заголовок',
    'post_content' => $content,     // Gutenberg-разметка
    'post_status'  => 'publish',
    'post_type'    => 'page',
    'post_author'  => 1,
    'post_name'    => 'page-slug',
]);

if (is_wp_error($post_id)) {
    echo "ERROR: " . $post_id->get_error_message() . "\n";
} else {
    echo "Page created! ID: {$post_id}\n";
}
```

**Деплой скрипта (два способа):**

**Вариант A — pipe напрямую (проще, без диска):**
```bash
cat /opt/data/script.php | ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i wp-demo php"
```
`docker exec -i` передаёт stdin в PHP-процесс. Не требует `/tmp` на контейнере. **Рекомендуется.**

**Вариант B — два шага через файл:**
```bash
cat /opt/data/script.php | ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec -i wp-demo sh -c 'cat > /tmp/script.php'"
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php /tmp/script.php 2>/dev/null"
```

**Проверка результата:** сразу после создания проверить количество named/freeform блоков:

```php
$saved = get_post($post_id);
$blocks = parse_blocks($saved->post_content);
$named = 0; $free = 0;
foreach ($blocks as $b) {
    if ($b['blockName']) $named++; else $free++;
}
echo "Blocks: {$named} named, {$free} freeform\n";
```

Ожидание: ~50% freeform от whitespace между блоками — это нормально. Если freeform > named — проблема с форматом комментариев (см. правило 1).
