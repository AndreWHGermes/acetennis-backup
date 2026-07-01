---
title: Gutenberg Block Development
name: gutenberg-block-development
description: Build custom Gutenberg blocks with block.json, render.php, dynamic rendering, block modes (GBM), and frontend integrations (Swiper/scrolling).
triggers:
  - gutenberg
  - wordpress block
  - gbm mode
  - gutenberg plugin
  - block mode
  - custom block
  - блок гутерберг
  - кастомный блок
  - gblocks
---

# Gutenberg Block Development

Build, style, and integrate custom Gutenberg blocks with block modes and frontend libraries.

## Architecture

- **block.json** — block registration metadata
- **render.php** — dynamic rendering (server-side, updates without resaving)
- **edit.js** — editor UI (if complex, else `@wordpress/create-block` scaffold)
- Block modes managed via separate plugin (`gblocks-block-modes`) storing modes in custom `wp_gblocks_block_modes` table

## GBM (Gutenberg Block Modes) System

Controls for blocks (core/group, core/gallery, core/quote) rendered as SelectControl in Inspector.

### Naming convention for CSS classes

```
gbm-{mode}          — works on all devices
gbm-{mode}-mob      — works ONLY on mobile (max-width: 781px)
```

**CRITICAL:** Mobile-only modes MUST have `-mob` suffix in the class name.  
Example: `gbm-grid-2-mob` (not `gbm-grid-2`) — the `-mob` tells the user at a glance it's mobile-only.

### Mode types

| Class | Device | Behaviour |
|---|---|---|
| `gbm-grid-2-mob` | mobile only | 2‑column CSS Grid (overrides desktop layout) |
| `gbm-scroll` | mobile only | Flex horizontal scroll, ~1.3 cards visible |
| `gbm-scroll-sm` | mobile only | Flex horizontal scroll, ~2.5 mini-cards visible |
| `gbm-slider` | all | Swiper, 1 slide, pagination + arrows |
| `gbm-slider-2` | all | Swiper, 2 slides desktop / 1 mobile |
| `gbm-slider-3` | all | Swiper, 3 slides desktop / 1 mobile |
| `gbm-slider-mob` | mobile only | Swiper on mobile, normal layout on desktop |
| `gbm-slider-free` | all | Swiper + freeMode — свободное листание как scroll (без пагинации/навигации) |
| `gbm-hide-mob` | mobile only | `display: none` |
| `gbm-quote-accent` | all | Styled blockquote with accent border + background |

### CSS pattern for mobile-only modes

Always wrap in `@media (max-width: 781px)`. On desktop the class does nothing.

```css
@media (max-width: 781px) {
    body .gbm-grid-2-mob {
        display: grid !important;
        grid-template-columns: repeat(2, 1fr) !important;
        gap: var(--wp--style--block-gap, 1rem);
    }
}
```

**CRITICAL — WP container specificity:** WordPress generates high-specificity inline styles like `.wp-container-core-group-is-layout-xxx { grid-template-columns: repeat(4, minmax(0px, 1fr)); }`. To override, use `body .classname` (2 class selectors vs WP's 1) inside the `@media` block. Plain `.classname` with `!important` may not work because both selectors have 1 class — WP's comes later in the DOM.

### CSS class rename patterns (pg- → gbm-, legacy classes → gbm-*)

When renaming class prefixes across a full WordPress stack (CSS + JS + DB + plugin defaults), all FOUR layers must be updated in sync. See `references/css-class-rename-patterns.md` for the complete protocol including the systematic `str_replace()` table and the `gbm_migrate_legacy_mode_names()` migration function.

**Critical order:** JS slider class checks (`slider-all` → `gbm-slider`, etc.) must be updated SIMULTANEOUSLY with DB content — if JS looks for `slider-all` but content has `gbm-slider`, the slider silently never initializes. No error, no console warning — just a block that doesn't slide.

### GBM Architecture: CSS classes vs data-attributes

**TL;DR — CSS classes via `registerBlockStyle()` is the correct approach. Data-attributes add overhead with no real benefit.**

#### Current approach: CSS classes (recommended, keep it)

GBM uses `registerBlockStyle()` — WordPress's native block style API. The mode class (`bm-card-hero`) is written into the block's `className` attribute and stored in `post_content`. On the frontend, WordPress adds it to the HTML automatically.

**Pros:**
- Zero PHP filters on frontend — no `render_block` overhead, no parsing
- Works with block editor previews out of the box
- Content survives plugin deactivation (CSS just stops applying)
- Smallest possible post_content size

**Cons:**
- `className` is shared space — user-added classes mix with GBM classes
- CSS selector `.bm-card-hero` can conflict with theme CSS at the same specificity level
- The HTML element carries a class that has meaning only inside the plugin context

#### Proposed alternative: data-attributes (not recommended)

Instead of CSS classes, the frontend HTML would carry `data-gbm-mode="bm-card-hero"`. The mechanism would be:

1. Store mode in `className` as before (required for editor preview)
2. Add a `render_block` PHP filter that reads the class and writes `data-gbm-mode`
3. CSS targets `[data-gbm-mode="bm-card-hero"]` instead of `.bm-card-hero`

**Problems:**
- **Extra PHP work on every page load** — `render_block` fires for every block, even cached pages
- **Data loss risk** — if the PHP filter is broken, deactivated, or conflicts with another plugin, the data-attribute disappears and ALL CSS targeting it breaks silently
- **No editor integration** — Gutenberg cannot render `data-gbm-mode` previews; classes are still needed for the editor
- **Larger HTML output** — both class (for editor) and data-attribute (for CSS) on every block
- **Same CSS specificity** — `[data-gbm-mode="X"]` has the same specificity (0,1,0) as `.bm-card-hero`. No CSS advantage.

#### When data-attributes actually make sense

Only ONE legitimate case: **JS reads the mode at runtime**. For example, if frontend.js needs to know which mode a block is in to configure Swiper differently (`data-gbm-mode="gbm-slider-3"` → 3 slides) — then adding a data-attribute via `render_block` makes sense because JS parsing `className` is fragile. The CSS itself should still target class selectors for performance.

#### Recommendation

- **Keep CSS classes** for styling (`[class*="bm-card-"]` or `.bm-card-hero`)
- **Clean up the CSS** — remove `!important`, use specific selectors (`html .bm-card-hero`)
- **If JS needs the mode** — add `data-gbm-mode` via a minimal `render_block` filter, but do NOT move CSS to data-attribute selectors
- **Absolutely DO NOT** replace `registerBlockStyle()` with a custom attribute system — it breaks editor preview, adds PHP overhead, and gains nothing

### editor.js: SelectControl вместо RadioControl

С 29.06.2026 UI переведён с `RadioControl` (радиокнопки, занимают много места) на `SelectControl` (компактный выпадающий список). Изменения в `editor.js`:

```javascript
// Было:
var RadioControl = wp.components.RadioControl;
el( RadioControl, { label, selected, options, onChange } )

// Стало:
var SelectControl = wp.components.SelectControl;
el( SelectControl, { label, value, options, onChange } )
```

**RadioControl → SelectControl differences:**
- `selected` → `value` (prop name change)
- RadioControl options: `{ label, value }` — same format for SelectControl
- SelectControl takes less vertical space, especially with 7+ options

### Editor integration (editor.js)

- Filters `blocks.registerBlockType` to add legacy attributes
- Filters `editor.BlockEdit` to inject SelectControl into InspectorControls
- Reads config from `window.GBlocksBlockModesConfig` built server-side via `gbm_get_editor_config()`
- Merges per-block options with `global/all` options
- `core/group` with grid layout maps to `core/group-grid` config key

### Frontend JS pattern (Swiper)

```javascript
// CORRECT ORDER: 1) prepare DOM  2) add UI  3) init Swiper
function prepareSwiperDOM(el) {
    var wrapper = document.createElement('div');
    wrapper.className = 'swiper-wrapper';
    // Use .children (not .firstChild) to avoid text nodes
    [].slice.call(el.children).forEach(function(child) {
        child.classList.add('swiper-slide');
        wrapper.appendChild(child);
    });
    el.appendChild(wrapper);
}

function addSliderUI(el, config) {
    var pag = document.createElement('div');
    pag.className = 'swiper-pagination';
    el.appendChild(pag);
    config.pagination = { el: pag, clickable: true };
    // Navigation buttons
    var next = document.createElement('div');
    next.className = 'swiper-button-next';
    el.appendChild(next);
    var prev = document.createElement('div');
    prev.className = 'swiper-button-prev';
    el.appendChild(prev);
    config.navigation = { nextEl: next, prevEl: prev };
}

// Init
el.classList.add('swiper');
prepareSwiperDOM(el);
addSliderUI(el, config);
new Swiper(el, { loop: true, slidesPerGroup: 1, autoHeight: false, watchSlidesProgress: true });
```

**CRITICAL — ORDER MATTERS:** pagination/nav elements MUST be created AFTER `prepareSwiperDOM` wraps children. If created before, they get trapped inside `.swiper-wrapper` as extra slides.

### Partial reveal pattern — slidesPerView: 'auto' + CSS 75%

Требование: на мобильном слайд занимает ~75% контейнера, виден край следующего слайда. На десктопе — N колонок во всю ширину.

#### Вариант A: Одиночный слайдер (gbm-slider)

```javascript
// Mobile: 75% partial reveal, Desktop: 1 full-width
base.slidesPerView = 'auto';        // mobile: CSS 75%
base.spaceBetween = 12;             // mobile gap
base.breakpoints = {};
base.breakpoints[781] = {
    slidesPerView: 1,               // desktop: full width
    spaceBetween: 0                 // no gap on desktop
};
```

```css
/* Mobile: partial reveal 75% + gap */
.gbm-slider.swiper .swiper-slide {
    flex-shrink: 0 !important;
    width: 75% !important;
}
/* Desktop: 1 full-width */
@media (min-width: 782px) {
    .gbm-slider.swiper .swiper-slide {
        width: 100% !important;
    }
}
```

#### Вариант B: Мульти-слайдер (gbm-slider-2, gbm-slider-3)

```javascript
// Mobile: 75% partial reveal, Desktop: N columns
base.slidesPerView = 'auto';        // mobile: CSS 75%
base.spaceBetween = 12;             // mobile gap
base.breakpoints = {};
base.breakpoints[781] = {
    slidesPerView: 3,               // desktop: N kolonok
    spaceBetween: 16                // desktop gap
};
```

```css
/* All sizes: let Swiper manage width by default */
.gbm-slider-3.swiper .swiper-slide {
    flex-shrink: 0 !important;
}
/* Mobile: partial reveal 75% */
@media (max-width: 781px) {
    .gbm-slider-3.swiper .swiper-slide {
        width: 75% !important;
    }
}
/* Desktop: Swiper управляет — НЕ ставить width вообще */
@media (min-width: 782px) {
    .gbm-slider-3.swiper .swiper-slide {
        /* ⚠️ КРИТИЧЕСКИ ВАЖНО: width НЕ пишем */
        /* Swiper сам ставит inline width через slidesPerView */
        /* !important перебьёт его inline-стиль */
    }
}
```

**Критическое правило:** НЕ ставить `width: auto !important` на десктопе для мульти-слайдеров — `!important` перебивает inline-расчёт Swiper, и слайды получают естественную ширину контента (шире контейнера). См. `references/swiper-breakpoints-and-pitfalls.md` → «width: auto !important — разрывает расчёт Swiper».

#### Проверка на десктопе (console)

```javascript
// Проверить ширину слайдов — должна рассчитываться через slidesPerView:
[].map.call(document.querySelectorAll('.gbm-slider-2.swiper, .gbm-slider-3.swiper'), function(el) {
  var slide = el.querySelector('.swiper-slide');
  return {
    containerW: parseInt(getComputedStyle(el).width),
    slideW: slide ? parseInt(getComputedStyle(slide).width) : 0,
    slidesPerView: el.swiperInstance ? el.swiperInstance.params.slidesPerView : '-'
  };
});
// Если slideW > containerW — CSS width перебил расчёт Swiper
```

### Free‑слайдер — Swiper + freeMode (scroll‑like)

Для блоков, которые должны вести себя как горизонтальный скролл, но через Swiper (плавное листание, `slidesOffsetBefore`, отзывчивость):

```javascript
// gbm-slider-free config
base.slidesPerView = 'auto';
base.spaceBetween = 12;
base.slidesOffsetBefore = 16;
base.slidesOffsetAfter = 0;
base.freeMode = true;               // ← ключевой параметр
base.freeModeMomentum = true;        // инерция после отпускания
base.freeModeMomentumRatio = 1;      // скорость затухания
```

**Особенности:**
- Не нужна пагинация и навигация — `addSliderUI()` должна проверять `config.freeMode` и `return` раньше
- Слайды 75% на мобильном, `slidesOffsetBefore` задаёт отступ первого слайда
- `overflow: hidden` на контейнере — обязателен (как для обычных слайдеров)
- CSS-стили — те же, что для gbm-slider (100vw, negative margin на мобильном)

### Добавление нового GBM-режима (полный цикл)

1. **frontend.js** — добавить `else if` блок в `getSwiperConfig()` и селектор в `initAll()`
2. **frontend.css** — добавить стили для нового класса (мобильный full-width, ширина слайдов и т.д.)
3. **БД** — вставить запись в `wp_gblocks_block_modes`:

```php
// Через PHP внутри контейнера (если нет mysql CLI)
require_once '/var/www/html/wp-load.php';
global $wpdb;
$table = $wpdb->prefix . 'gblocks_block_modes';
$wpdb->insert($table, [
    'block_name'    => 'core/group',
    'control_label' => 'Режим блока',
    'option_label'  => 'Free-слайдер',
    'option_class'  => 'gbm-slider-free',
    'sort_order'    => $max_sort + 1,
    'is_active'     => 1,
]);
```

4. **Проверка** — выбрать режим в редакторе WordPress для любого Group/Gallery блока

### addSliderUI — freeMode guard

```javascript
function addSliderUI(el, config) {
    if (config.freeMode) return; // freeMode — без UI (пагинация/навигация)
    // ... стандартное добавление pagination + navigation ...
}
```

### Swiper config tuning

```javascript
// REQUIRED for all GBM sliders:
{
    loop: false,             // 🚫 USER PREFERENCE: Фёдор explicitly said "не должны прокручиваться бесконечно"
    slidesPerGroup: 1,       // scrolls exactly 1 slide at a time (NOT the default!)
    autoHeight: false,       // prevents container height jumps on slide change
    spaceBetween: 16,        // consistent gap between slides
    watchSlidesProgress: true,
}
```

### 🚨 Swiper v11 CDN — use swiper-bundle.min.js, not swiper.min.js

Swiper v11 CDN `swiper.min.js` is **core only** — no Pagination or Navigation modules. Use `swiper-bundle.min.js`:
```javascript
// ✅ CORRECT — includes all modules
wp_enqueue_script('swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js', [], '11', true);
```

### 🚨 Pagination needs explicit type: 'bullets'

In Swiper v11, pass `type: 'bullets'` explicitly:
```javascript
config.pagination = { el: pag, clickable: true, type: 'bullets' };
```

**⚠️ CRITICAL — use DOM reference, NOT string selector:**
```javascript
// ✅ RIGHT — scopes to this Swiper instance
config.pagination = { el: pag, clickable: true, type: 'bullets' };

// ❌ WRONG — string selector matches FIRST element globally
// When multiple Swipers on one page, all try to use the first .swiper-pagination
config.pagination = { el: '.swiper-pagination', clickable: true, type: 'bullets' };
```

Same for navigation:
```javascript
// ✅ RIGHT
config.navigation = { nextEl: nextBtn, prevEl: prevBtn };

// ❌ WRONG — string selector .swiper-button-next matches first one globally
config.navigation = { nextEl: '.swiper-button-next', prevEl: '.swiper-button-prev' };
```

**SYMPTOM:** when multiple Swipers are on the same page with CSS string selectors — pagination/navigation of the first slider controls ALL sliders, or pagination bullets are missing on subsequent sliders.

### 🚨 Navigation buttons vs pagination — diagnosis

Two white circles with border = navigation buttons (`.swiper-button-prev/next`), not pagination. Check before fixing.

### 🚨 slidesOffsetBefore causes spacing issues

Set `slidesOffsetBefore: 0` and `slidesOffsetAfter: 0` unless explicit padding is desired. Always reset in breakpoints.

**`loop: false` — сознательное решение.** Фёдор явно сказал: "Слайдеры как будто прокручиваются бесконечно, они не должны прокручиваться бесконечно." Sliders reach the last slide and stop. No circular scroll. If the user asks for infinite scroll later, switch to `loop: true`. This is a DIRECT user preference — do not default to `loop: true` when creating new sliders.

**`slidesPerGroup: 1` is NOT the Swiper default.** Without it, Swiper scrolls `slidesPerView` slides at once — so a slider with 3 desktop slides scrolls all 3 together and the user sees "все вместе скролятся налево". Always set explicitly.

### Swiper spaceBetween — CRITICAL for gap between slides

Без `spaceBetween` слайды прилипают друг к другу в упор:
```javascript
// ✅ RIGHT — gap между слайдами
base.spaceBetween = 16;

// ❌ WRONG — слайды слипаются
base.spaceBetween = 0;  // (только для gbm-slider, где 1 слайд на всю ширину)
```

**Правило:** Для мульти-слайдеров (gbm-slider-2, gbm-slider-3) — всегда `spaceBetween >= 16` на десктопе. Для partial-reveal на мобильном — `spaceBetween: 12`.

Для одиночного слайдера (gbm-slider): `spaceBetween: 0` на десктопе (1 слайд во всю ширину), `spaceBetween: 12` на мобильном (75% partial reveal).

### Mobile edge padding: slidesOffsetBefore/After (рекомендуется)

Когда слайдер на мобильном растянут на всю ширину экрана (100vw + negative margin), первый слайд прилипает к левому краю — выглядит так, как будто обрезан.

#### ✅ Подход A: Swiper slidesOffsetBefore/After (рекомендуется)

`slidesOffsetBefore`/`slidesOffsetAfter` — нативные Swiper-параметры, добавляющие отступ от краёв слайдера. Работает с `overflow: hidden` на контейнере (не ломает скрытие слайдов).

```javascript
var base = {
    slidesOffsetBefore: 24,        // отступ слева на мобильном
    slidesOffsetAfter: 24,         // отступ справа на мобильном
    slidesPerView: 'auto',         // mobile: CSS width 75%
    spaceBetween: 12,              // gap между слайдами на мобильном
    breakpoints: {
        781: { 
            slidesPerView: 1,
            spaceBetween: 0,
            slidesOffsetBefore: 0, // на десктопе без отступов
            slidesOffsetAfter: 0
        }
    }
};
```

**Критически:** `slidesOffsetBefore/After` НУЖНО сбрасывать в 0 в breakpoints для десктопа. Если не сбросить, отступ останется и на больших экранах.

**Точная настройка:** пользователь может запрашивать изменение `slidesOffsetBefore` по 2px (20→18→16→...). Это нормальный процесс подгонки под визуальный дизайн. Каждое изменение — через `sed -i "s/slidesOffsetBefore = N;/slidesOffsetBefore = M;/g"` в JS файле. Применяется сразу (JS без кеширования).

**CSS при этом подходе:** только `width: 75% !important` на mobile, никаких padding-костылей:

```css
/* Mobile: partial reveal + full-width stretch */
@media (max-width: 781px) {
    .gbm-slider.swiper .swiper-slide,
    .gbm-slider-2.swiper .swiper-slide,
    .gbm-slider-3.swiper .swiper-slide,
    .gbm-slider-mob.swiper .swiper-slide {
        width: 75% !important;
    }
    .gbm-slider.swiper,
    .gbm-slider-2.swiper,
    .gbm-slider-3.swiper,
    .gbm-slider-mob.swiper {
        width: 100vw !important;
        margin-left: calc(-50vw + 50%) !important;
        margin-right: calc(-50vw + 50%) !important;
        max-width: none !important;
        border-radius: 0 !important;
        overflow: hidden !important;  /* ⚠️ keep hidden — Swiper сам управляет translateX */
    }
}
/* Desktop: single slider full width */
@media (min-width: 782px) {
    .gbm-slider.swiper .swiper-slide { width: 100% !important; }
}
```

**Почему это лучше CSS-подхода:**
- Единообразный отступ для ВСЕХ слайдов (не только first-child) ✅
- `overflow: hidden` сохраняется — Swiper корректно скрывает слайды за пределами viewport ✅
- Нет CSS-специфичности и !important войны ✅
- Отступ переносит слайд, а не добавляет padding внутри — расчёт ширины не ломается ✅

**❌ Чего НЕ нужно делать (известные проблемы):**

| Подход | Проблема |
|---|---|
| `padding-left: 24px` на `.swiper-slide:first-child` | Только первый слайд имеет отступ, остальные прижаты к краю |
| `padding-left: 24px` на `.swiper-wrapper` + `overflow: visible` | `overflow: visible` ломает скрытие слайдов — все слайды видны одновременно |
| `width: auto !important` на десктопе для мульти-слайдеров | `!important` перебивает inline-расчёт ширины Swiper → слайды шире контейнера |
| CSS `::after` на `.swiper-wrapper` для отступа последнего слайда | Псевдоэлемент ВНУТРИ wrapper'а — Swiper сдвигает его translateX вместе со слайдами. Последний слайд всё равно упирается в край. Использовать `slidesOffsetAfter` в JS-конфиге |

**Проверка в браузере:**
```javascript
// Проверить ширину контейнера и отступ
document.querySelectorAll('.swiper').forEach(function(el) {
    var rect = el.getBoundingClientRect();
    var wrapper = el.querySelector('.swiper-wrapper');
    var style = wrapper ? window.getComputedStyle(wrapper) : null;
    console.log(el.className,
        'containerW:', Math.round(rect.width),
        'viewport:', window.innerWidth,
        'fullWidth?', Math.abs(rect.width - window.innerWidth) < 50,
        'paddingLeft:', style ? style.paddingLeft : '?');
});
```

### CSS width handling — single vs multi slider (CRITICAL)

```css
/* ⚠️ НИКОГДА НЕ ДЕЛАЙ так для мульти-слайдеров на десктопе: */
@media (min-width: 782px) {
    .gbm-slider-2.swiper .swiper-slide {
        width: auto !important;  /* ❌ !important перебивает inline-расчёт Swiper */
    }
}
```

`!important` на `width: auto` заставляет браузер игнорировать inline-стиль, который Swiper устанавливает для slidesPerView N. В результате слайды получают естественную ширину контента, которая может быть ШИРЕ контейнера.

**Правильный подход:**
```css
/* Default (all sizes): не задаём ширину — Swiper сам считает */
.gbm-slider-2.swiper .swiper-slide,
.gbm-slider-3.swiper .swiper-slide {
    /* width не задаём — Swiper управляет */
}

/* Mobile: partial reveal 75% */
@media (max-width: 781px) {
    .gbm-slider-2.swiper .swiper-slide,
    .gbm-slider-3.swiper .swiper-slide {
        width: 75% !important;
    }
}

/* Desktop: не трогаем width — Swiper ставит inline */
@media (min-width: 782px) {
    .gbm-slider-2.swiper .swiper-slide,
    .gbm-slider-3.swiper .swiper-slide {
        /* ничего не пишем — !important только сломает */
    }
}
```

### Diagnostic table: user complaints → Swiper fixes

| Пользователь говорит... | Причина | Фикс |
|---|---|---|
| "Все слайды скролятся вместе налево" | `slidesPerGroup` не установлен (по умолчанию = slidesPerView) | `slidesPerGroup: 1` |
| "Не могу отскроллить обратно" | `loop: false` (по умолчанию) | `loop: true` |
| "На десктопе показывает 1 слайд вместо 3" | breakpoints перевёрнуты (mobile override на десктопе) | См. «Swiper breakpoints direction» ниже |
| "Слайдер не работает на мобильном" | `gbm-slider-mob` init не проверяет ширину экрана | init только при `innerWidth < 781` |
| "Контейнер дёргается при переключении" | `autoHeight: true` | `autoHeight: false` |
| "Первый слайд с отступом, остальные — прижаты к краю" | CSS padding-left на :first-child вместо Swiper-параметров | Использовать slidesOffsetBefore: 24 + slidesOffsetAfter: 24 в Swiper config |
| "Все слайды видны сразу, слайдер не листается" | overflow: visible на контейнере (из-за CSS-подхода к padding) | Вернуть overflow: hidden, использовать slidesOffsetBefore/After |
| "Последний слайд в упор к правому краю" | На мобильном нет slidesOffsetAfter или CSS ::after на wrapper (не работает — translateX сдвигает) | Установить slidesOffsetAfter: 24 в base-конфиге (mobile), сбросить в 0 в breakpoints. CSS ::after не использовать |
| "Слайдер съехал влево / слайды смещены" | Group block имеет `layout: {"type":"constrained"}` — добавляет padding и max-width, конфликтует с full-width CSS слайдера (100vw + negative margin) | В редакторе: выбрать блок → Block → Layout → сменить с Constrained на Flex / Flex Wrap: nowrap. Или через wp-cli: заменить `"type":"constrained"` на `"type":"flex","flexWrap":"nowrap"` в post_content через php: `str_replace('"type":"constrained"', '"type":"flex","flexWrap":"nowrap"', $post->post_content)` |
| "gbm-slider-mob сетка не работает на десктопе" | CSS `.gbm-slider-mob` (1 класс) пытается переопределить `.gbm-slider-mob.swiper` (2 класса) с `display: block !important`. Одинаковый уровень `!important`, но разная специфичность — 2 класса побеждают 1 | Использовать `.gbm-slider-mob.swiper` (2 класса) в media query для десктопа. Либо вставлять `swiper` класс сразу в post_content (`className":"gbm-slider-mob swiper"`), чтобы элемент имел оба класса при загрузке страницы |
| "Карточки разной высоты в скроллах" | Смешанные типы карточек (Cover, bm-card-stack, текст) имеют разную естественную высоту | Добавить `.swiper-slide > * { height: 100% !important; display: flex; flex-direction: column; }` в CSS, чтобы все дочерние элементы слайдов растягивались на всю высоту |

### 🚨 Layout `constrained` — главная причина смещения слайдеров

Когда Group блок в Gutenberg имеет `layout: {"type":"constrained"}`, WordPress добавляет:
- Внутренние padding (`padding-left`, `padding-right`)
- `max-width` на контейнер

Эти стили **конфликтуют** с full-width CSS слайдера (`width: 100vw !important; margin-left: calc(-50vw + 50%)`). Padding не даёт слайдеру правильно выровняться по краю экрана.

**Симптомы:**
- На мобильном слайды съехали влево (смещены)
- Отступ между слайдами и краем экрана не совпадает с ожидаемым
- Контейнер слайдера уже viewport из-за padding родителя

**Фикс через wp-cli:**
```php
require_once '/var/www/html/wp-load.php';
$post = get_post(POST_ID);
$content = str_replace(
    '"type":"constrained"',
    '"type":"flex","flexWrap":"nowrap"',
    $post->post_content
);
wp_update_post(['ID' => POST_ID, 'post_content' => $content]);
```

**Фикс в редакторе:** выбрать блок → Block → Layout → сменить Constrained на Flex.

### 🚨 str_replace('-->', '') — разрушает ВСЕ блоки WordPress

```php
// ❌ НИКОГДА так не делайте — удаляет закрывающие комментарии ВСЕХ блоков!
$content = str_replace('-->', '', $content);  // уничтожает <!-- /wp:heading -->, <!-- /wp:paragraph --> и т.д.
```

WordPress блоки обрамлены `<!-- wp:blockname -->` / `<!-- /wp:blockname -->`. Удаление `-->` превращает каждый HTML-комментарий в видимый текст `<!— wp:blockname` — вся страница становится непригодной для чтения.

**Безопасная альтернатива — удалять ТОЛЬКО точную строку:**
```php
// ✅ Удаляет только полный комментарий separator
$content = str_replace('<!-- wp:separator -->', '', $content);

// ✅ Удаляет фрагмент только если он торчит как текст после битого блока
$content = str_replace('wp:separator', '', $content);
```

### Правило редактирования CSS/JS файлов: НЕ ПЕРЕЗАПИСЫВАТЬ ЦЕЛИКОМ

**Критическое правило:** никогда не переписывать CSS и JS файлы полностью через `write_file` или base64-заливку, когда нужно только добавить новый класс или модифицировать пару строк.

Почему:
- Легко потерять невидимые правки (scroll-snap, gap, padding)
- CSS порядок правил может измениться, ломая каскад
- Размер файла и контрольные суммы меняются — сложнее откатить

**Правильная процедура:**
1. Прочитать файл через `docker exec container cat`
2. Внести точечные изменения через `sed` или `patch`
3. Проверить diff после каждого изменения

Для добавления нового селектора к существующему CSS-правилу:
```bash
# ✅ Правильно: добавить селектор к существующему правилу
docker exec wp-demo sh -c "sed -i 's/.gbm-slider-mob.swiper/.gbm-slider-mob.swiper, .gbm-slider-free.swiper/g' frontend.css"

# ❌ Неправильно: переписать весь CSS файл
echo "new content" > frontend.css  # НЕТ!
```

Для добавления нового блока в JS:
```bash
# ✅ Правильно: вставить строку перед маркером
docker exec wp-demo sh -c "sed -i '/return base;/i\\        } else if (el.classList.contains(\\\"gbm-slider-free\\\")) { ...' frontend.js"
```

### slidesPerView на мобильном — 'auto' vs 1

Конфигурация Swiper с `slidesPerView='auto'` на мобильном (базовый конфиг) И `slidesPerView=3` на десктопе (breakpoint) даёт частичный показ: каждый слайд 75% контейнера, видно ~1.3 слайда.

Если нужно **1 слайд целиком** на мобильном, а несколько на десктопе:
```javascript
// ✅ Правильная мобильная конфигурация
base.slidesPerView = 1;              // mobile: 1 полный слайд
base.breakpoints[781] = {
    slidesPerView: 3,                // desktop: 3 слайда
    spaceBetween: 16
};

// ❌ Неправильно (слайды видны все сразу на мобильном)
base.slidesPerView = 'auto';         // mobile: 75% — частичный показ
base.breakpoints[781] = {
    slidesPerView: 3,                // desktop: 3
};
```

**Правило:** `slidesPerView` в base = mobile. Если нужен строго 1 слайд — пиши `1`, а не `'auto'`. `'auto'` используй только когда нужен partial reveal (когда видно край следующего слайда).

### Debugging workflow: когда слайдеры сломались

Последовательность проверки (от внешнего к внутреннему):

1. **JS-консоль браузера** — проверить, что Swiper инициализирован: `document.querySelectorAll('.swiper-initialized').length`. Если 0 — JS не выполняется (синтаксическая ошибка в frontend.js, не загрузился CDN, конфликт с другим скриптом).
2. **frontend.js (плагин)** — проверить содержимое: `docker exec wp-demo cat /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.js`. Убедиться, что файл не был повреждён при передаче (сравнить размер/хэш с локальной копией).
3. **frontend.css (плагин)** — проверить CSS правила для мобильного (≤781px) и десктопа (≥782px). Убедиться что `overflow: hidden !important` есть для мобильного full-width.
4. **Контент страницы в БД (post_content)** — самая частая скрытая причина. Проверить через: `docker exec wp-demo wp --allow-root post get ID --field=post_content | grep 'gbm-slider'`. Искать:
   - `"layout":{"type":"constrained"}` — добавляет padding, ломает full-width
   - `"swiper"` в className — добавляется вручную? не критично, но может дублироваться
   - Правильные классы `gbm-slider`, `gbm-slider-2` и т.д.
5. **Размер экрана** — проблема может быть только на мобильном (<781px). Проверять на телефоне или эмуляции.
6. **Откат изменений пошагово** — если внесено несколько правок, откатить до заведомо рабочей версии (.bak) и добавлять изменения по одному, проверяя после каждого.
7. **Gutenberg редактор** — проверить настройки блока: Layout, дополнительные CSS классы. Конфликтующие настройки могут быть не видны в post_content напрямую (хранятся в блоке).

### Swiper breakpoints direction (CRITICAL)

Swiper breakpoints are **MIN-width triggers**. Base config = mobile default, breakpoints = desktop override.

```javascript
// ✅ RIGHT: mobile-first
base.slidesPerView = 1;                         // mobile: 1 slide
base.spaceBetween = 0;                          // mobile: no gap
base.breakpoints = {};
base.breakpoints[781] = { slidesPerView: 3, spaceBetween: 16 };  // desktop: 3 slides

// ❌ WRONG: desktop-first  (breaks slider-2/slider-3 on desktop!)
base.slidesPerView = 3;
base.breakpoints[781] = { slidesPerView: 1, spaceBetween: 0 };   // tries to override on mobile
```

**Why the wrong pattern breaks:** When base has `slidesPerView: 3` and the breakpoint tries to override at 781px, the override fires on EVERY screen >= 781px (desktop too). On desktop you get 1 slide. Always base=mobile, breakpoint=desktop.

#### gbm-slider-mob: desktop grid fallback

Когда gbm-slider-mob должен на десктопе отображаться как CSS grid, а на мобильном как Swiper:

```css
/* Desktop: CSS grid 3 columns */
@media (min-width: 782px) {
    .gbm-slider-mob.swiper {
        display: grid !important;
        grid-template-columns: repeat(3, 1fr) !important;
        gap: var(--wp--style--block-gap, 1rem) !important;
    }
    .gbm-slider-mob.swiper .swiper-wrapper {
        display: contents !important;
    }
    .gbm-slider-mob.swiper .swiper-slide {
        width: auto !important;
    }
}
```

**Важно:** Использовать `.gbm-slider-mob.swiper` (два класса), потому что JS добавляет `.swiper` класс на элемент. Без второго класса существующее CSS-правило `.gbm-slider-mob.swiper { display: block !important }` (из mobile full-width) побеждает grid-селектор с той же специфичностью.

### 🚨 CSS specificity trap: same-selector `!important` conflict

**Проблема:** Когда два CSS-правила используют ОДИНАКОВЫЙ селектор с `!important`, побеждает то, что расположено ПОЗЖЕ в файле (каскад). Это не зависит от медиа-запросов.

**Реальный пример (28.06.2026):**
```css
/* Правило 1 — в начале frontend.css */
.gbm-slider-mob.swiper {
    display: block !important;  /* mobile full-width */
}

/* Правило 2 — позже в том же файле, @media (min-width: 782px) */
@media (min-width: 782px) {
    .gbm-slider-mob.swiper {
        display: grid !important;  /* desktop grid — НО это ТОТ ЖЕ селектор */
    }
}
```

Оба правила имеют одинаковую специфичность (2 класса + `!important`). Каскад: Правило 2 идёт позже → побеждает на десктопе. НО: медиа-запрос может быть расположен ДО мобильных правил из-за порядка в файле.

**Решение:** 
1. Располагать `@media (min-width: N)` ПОСЛЕ всех базовых правил в файле, чтобы каскад работал в пользу десктопа
2. Если не помогает — увеличить специфичность: `body .gbm-slider-mob.swiper` (3 класса)
3. Вставлять `swiper` класс прямо в post_content: `className":"gbm-slider-mob swiper"` — чтобы элемент имел оба класса сразу при загрузке

## Equal-height cards in sliders

Когда в одном слайдере смешаны карточки разных типов (Cover с картинкой, bm-card-stack с img, текстовая), они имеют разную естественную высоту. Выглядит как «прыгающие» карточки при скролле.

**Решение — CSS через frontend.css:**

```css
/* Все дочерние элементы слайда растягиваются на всю высоту */
.gbm-slider .swiper-slide > *,
.gbm-slider-2 .swiper-slide > *,
.gbm-slider-3 .swiper-slide > *,
.gbm-slider-mob .swiper-slide > *,
.gbm-scroll .swiper-slide > *,
.gbm-scroll-sm .swiper-slide > * {
    flex: 1 1 auto !important;
    height: 100% !important;
    display: flex;
    flex-direction: column;
}
```

**Для gbm-slider-mob на десктопе (CSS Grid) — дочерние блоки напрямую:**
```css
@media (min-width: 782px) {
    .gbm-slider-mob.swiper .bm-card-stack,
    .gbm-slider-mob.swiper .wp-block-cover {
        height: 100% !important;
    }
}
```

**Проверка в браузере:**
```javascript
// Вывести высоты всех слайдов
['gbm-slider','gbm-slider-2','gbm-slider-3','gbm-slider-mob','gbm-scroll','gbm-scroll-sm'].forEach(function(cls) {
    var slides = document.querySelectorAll('.' + cls + ' .swiper-slide');
    var heights = Array.from(slides).map(function(el) {
        return Math.round(el.getBoundingClientRect().height);
    });
    var allEqual = new Set(heights).size <= 1;
    console.log(cls + ':', heights, allEqual ? '✅ EQUAL' : '❌ NOT EQUAL');
});
```

### gbm-slider-mob: init/destroy on resize lifecycle

```javascript
function initGbmSliderMob() {
    document.querySelectorAll('.gbm-slider-mob').forEach(function(el) {
        if (window.innerWidth >= 781) return; // desktop: skip

        var config = {
            slidesPerView: 1, slidesPerGroup: 1,
            spaceBetween: 0, loop: true,
            autoHeight: false, watchSlidesProgress: true,
        };
        el.classList.add('swiper');
        prepareSwiperDOM(el);
        addSliderUI(el, config);
        el._swiper = new Swiper(el, config);
    });
}

function destroyGbmSliderMob() {
    document.querySelectorAll('.gbm-slider-mob').forEach(function(el) {
        if (el._swiper) {
            el._swiper.destroy(true, true);
            delete el._swiper;
        }
        // restore original DOM: unwrap .swiper-wrapper
        var wrapper = el.querySelector('.swiper-wrapper');
        if (wrapper) {
            var parent = wrapper.parentNode;
            while (wrapper.firstChild) {
                parent.insertBefore(wrapper.firstChild, wrapper);
            }
            parent.removeChild(wrapper);
        }
        // remove swiper classes and UI elements
        el.classList.remove('swiper');
        [].slice.call(el.querySelectorAll('.swiper-pagination, .swiper-button-next, .swiper-button-prev, .swiper-slide')).forEach(function(ui) {
            if (ui) ui.classList.remove('swiper-pagination', 'swiper-button-next', 'swiper-button-prev', 'swiper-slide');
        });
    });
}

// Bind resize
var resizeTimer;
window.addEventListener('resize', function() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function() {
        var onMobile = window.innerWidth < 781;
        if (onMobile) {
            destroyGbmSliderMob();
            initGbmSliderMob();
        } else {
            destroyGbmSliderMob();
        }
    }, 200);
});
```

### Full frontend.js structure

```javascript
(function() {
    // 1. Helper: prepare Swiper DOM (wrap children in .swiper-wrapper, add .swiper-slide)
    function prepareSwiperDOM(el) {
        var wrapper = document.createElement('div');
        wrapper.className = 'swiper-wrapper';
        wrapper.setAttribute('data-gbm','1');

        // 🚨 Gutenberg wraps nested blocks in wp-block-group__inner-container
        // el.children gives only the inner-container → 1 "slide" with ALL groups
        var container = el.querySelector(':scope > .wp-block-group__inner-container');
        var children = container ? [].slice.call(container.children) : [].slice.call(el.children);

        children.forEach(function(child) {
            child.classList.add('swiper-slide');
            wrapper.appendChild(child);
        });

        if (container && container.children.length === 0) {
            container.remove();
        }

        el.appendChild(wrapper);
    }

    // 2. Helper: add pagination + nav buttons AFTER wrapper
    function addSliderUI(el, config) {
        var pag = document.createElement('div');
        pag.className = 'swiper-pagination';
        el.appendChild(pag);
        config.pagination = { el: pag, clickable: true };
        var next = document.createElement('div');
        next.className = 'swiper-button-next';
        el.appendChild(next);
        var prev = document.createElement('div');
        prev.className = 'swiper-button-prev';
        el.appendChild(prev);
        config.navigation = { nextEl: next, prevEl: prev };
    }

    // 3. Init: loop over all gbm-slider* classes
    function initSwipers() {
        var onMobile = window.innerWidth < 781;

        // Always-on sliders (gbm-slider, gbm-slider-2, gbm-slider-3)
        var sliderTypes = [
            { sel: '.gbm-slider',   perView: 1 },
            { sel: '.gbm-slider-2', perView: 2 },
            { sel: '.gbm-slider-3', perView: 3 },
        ];
        sliderTypes.forEach(function(t) {
            document.querySelectorAll(t.sel).forEach(function(el) {
                var config = {
                    slidesPerView: onMobile ? 1 : t.perView,
                    slidesPerGroup: 1,
                    spaceBetween: onMobile ? 0 : 16,
                    loop: true,
                    autoHeight: false,
                    watchSlidesProgress: true,
                };
                if (t.perView > 1) {
                    config.breakpoints = {};
                    config.breakpoints[781] = { slidesPerView: t.perView, spaceBetween: 16 };
                }
                el.classList.add('swiper');
                prepareSwiperDOM(el);
                addSliderUI(el, config);
                new Swiper(el, config);
            });
        });

        // Mobile-only slider (gbm-slider-mob)
        initGbmSliderMob();
    }

    // 4. Run on DOMContentLoaded
    document.addEventListener('DOMContentLoaded', initSwipers);
})();
```

## Plugin file structure

```
wp-content/plugins/bm-blocks/
├── bm-blocks.php
├── blocks/
│   ├── card/
│   ├── slider/
│   └── tooltip/
├── build/
└── node_modules/
```

## CDN choices

- **Swiper v11** — slider/carousel (preferred over Splide)
- Load via CDN, enqueue in `wp_enqueue_scripts` hook

## 📖 References

- `references/headless-browser-limitations.md` — Gutenberg editor does NOT load in headless Chromium; safe fallbacks
- See `references/slider-card-types.md` for reusable card type templates (A-E).

### 📦 Content patterns (hero, typography, lists, tables) + Programmatic content editing

See `references/gutenberg-content-patterns.md` for reusable Gutenberg block markup.

See `references/php-block-content-editing.md` for programmatically modifying Gutenberg block attributes in post_content via PHP (`parse_blocks()` + `serialize_blocks()`). Useful for batch-updating Cover block colors, swapping GBM layout modes, or fixing block attributes across multiple posts without going through the editor.
- **6 Hero formats**: text+image split, image background, text+stats grid, dark+numbers, light split, CTA gradient
- **Typography**: all 6 heading levels with responsive `clamp()` sizes, 4 paragraph sizes
- **Styled lists**: checkmark list (✓) and numbered circles with CSS counter
- **Responsive table**: horizontal scroll on mobile via `.bm-table-wrap` wrapper

## 🚚 Moving blocks between locations (theme → plugin, dir rename)

When moving a custom Gutenberg block from a theme's `/blocks/` directory to a plugin, or when renaming a block's parent directory:

1. **Copy the block directory** to the new location
2. **Update block.json** — the `style`, `editorStyle`, and `render` paths are **relative to block.json itself** (e.g. `"file:./style.css"`), so they work from any location without changes
3. **Remove `editorScript` from block.json** — instead pass it via the second parameter of `register_block_type()`:
   ```php
   wp_register_script("my-editor", plugins_url("index.js", __FILE__), [...], null, true);
   register_block_type(__DIR__ . "/blocks/my-block", array(
       "editor_script" => "my-editor",
   ));
   ```
   ⚠️ Set `editor_script` during `init` (in the register call), NOT in `enqueue_block_editor_assets` — that's too late and WordPress will have already ignored it.
4. **Remove block directory** from the old location
5. **Remove old manual enqueue** code from the theme's `functions.php`/`register-blocks.php`
6. **Deactivate/reactivate** the plugin to pick up the block
7. **Keep the block name unchanged** (e.g. `gbm-template/card`) — existing pages using this block will keep working

**Block name matters:** If you change `"name": "gbm-template/card"` to `"name": "bm/card"`, ALL existing pages using the old block will show "Block has been deleted or is unavailable" errors. Only rename when you also migrate post content.

See `references/docker-deployment-patterns.md` for detailed SSH deployment patterns including base64 encoding for complex file writes.

## Pitfalls

- **Theme/plugin rename breaks JS property syntax**: When renaming a prefix like `gblocks` → `gbm-template`, any JavaScript property name with a hyphen like `el.gbm-templateNavContainer` is a **SyntaxError** (`el.gbm - templateNavContainer` = subtraction). This silently kills the entire function. Properties on DOM elements must use camelCase: `el.gbmTemplateNavContainer`. Also affects dataset: `el.dataset.gbmTemplateSwiperPrepared` (not `el.dataset.gbm-templateSwiperPrepared`). **Always lint the JS after rename**: `node --check path/to/file.js`.

- **CSS specificity trap for mobile grid modes**: Rules inside `#primary .entry-content` (specificity 0,1,1) beat class-only selectors like `.is-layout-grid.gbm-grid-2-mob` (specificity 0,2,0) because an ID selector beats two class selectors. Mobile grid overrides MUST use the same `#primary .entry-content` prefix. Also handle the `landing-grid-scroll` variant that JS adds to grids with >3 children.

- **Splide → Swiper migration**: DOM structure changes, JSON options format differs
- **`--post_content-file` WP-CLI bug**: use `CONTENT=$(cat file) && wp post update N --post_content="$CONTENT"` instead
- **File ownership**: render.php, block.json must be `www-data:www-data` or nginx returns 500
- **`editorScript` timing**: in block.json may load too early — use manual `wp_enqueue_script` in `enqueue_block_editor_assets`
- **CSS class conflicts**: always prefix project classes (`gbm-*`, `bm-*`)
- **Swiper DOM**: requires `.swiper-wrapper` + `.swiper-slide` structure; use `.children` not `.firstChild` to avoid text-node issues
- **Swiper + WP Grid conflict**: when Swiper adds `.swiper` class, CSS must override `display: block !important` + `grid-template-columns: none !important` to prevent WP's `is-layout-grid` from breaking the slider layout
- **Swiper config**: set `loop: false` (user req: "не бесконечно"), `slidesPerGroup: 1`, `autoHeight: false` — loop=false stops at last slide, slidesPerGroup=1 scrolls one slide at a time, autoHeight=false prevents container jumps
- **Mobile full-width**: sliders on mobile should span `100vw` + negative margin — see `references/mobile-fullwidth-and-scroll-fix.md`
- **Scroll blocks with Gutenberg**: `gbm-scroll` and `gbm-scroll-sm` need `> .wp-block-group__inner-container` + `> * > *` selectors because Gutenberg wraps children in `__inner-container` — see `references/mobile-fullwidth-and-scroll-fix.md`
- **Swiper UI order**: NEVER create pagination/nav elements before wrapping slides in `.swiper-wrapper` — they'll end up inside the wrapper as extra `.swiper-slide` elements
- **File deployment to Docker containers**: use `cat localfile | ssh host "docker exec -i container sh -c 'cat > /path/in/container'"` — `docker cp` from SSH pipe doesn't work reliably. For JS/PHP files with quotes that get stripped by SSH, use **base64 method**: encode locally, copy to host, decode into container (см. `ssh-from-container` skill).
- **SSH heredoc + quotes**: `ssh host "cat > file << \"DELIM\""` strips ALL quotes from the content (single AND double quotes in JS/PHP become bare identifiers). Never pass JS/PHP via heredoc over SSH. Always write the file locally, then `cat localfile | ssh host "..."` or use Python with proper escaping. Example of the bug: `'use strict'` becomes `use strict`, `'swiper'` becomes `swiper`, causing SyntaxError.
- **DB updates without mysql CLI**: use `php -r 'global $wpdb; require "/var/www/html/wp-load.php"; $wpdb->update(...)'` inside the container — works even when `wp db query` fails due to missing mysql binary
- **WP-CLI content update**: `--post_content-file` may produce empty content — use `CONTENT=$(cat file) && wp post update N --post_content="$CONTENT"` instead
- **GBM rename pitfall**: when renaming a mode class, update BOTH the `newClasses` map in editor.js AND the `$migrations` map in PHP — otherwise existing posts lose their mode
- **Duplicate rows in wp_gblocks_block_modes**: `gbm_seed_default_modes()` with `$wpdb->replace()` creates duplicates when old entries aren't cleared. Check with `SELECT COUNT(*) FROM wp_gblocks_block_modes GROUP BY block_name, option_class HAVING COUNT(*) > 1`. Clean with `DELETE FROM wp_gblocks_block_modes WHERE option_class IN ('slider-mobile','slider-all','mobile-hide','scroll-row','scroll-row-mini','slider-pc-2','slider-pc-3','quote-accent','mobile-stack-2')`. Fix: check existence before insert.
- **Slider JS class check mismatch**: After renaming `slider-all` → `gbm-slider`, `slider-pc-3` → `gbm-slider-3` etc., the JS in `gutenberg-scripts.js` still checks `el.classList.contains('slider-all')`. The slider silently never initializes — no console error. Fix: update ALL `.contains()` checks in JS simultaneously with DB content changes. Symptom: block has `swiper` class but no `swiper-initialized`.
- **Conflicting theme slider.js**: если в теме WordPress есть свой `slider.js`, который ищет `.swiper` через `document.querySelectorAll('.swiper')` и создаёт Swiper поверх существующего — он перебивает конфигурацию gblocks. Симптомы: `loop: true` (вместо `false`), autoplay включается, breakpoints ломаются. Фикс: закомментировать enqueue theme slider.js в functions.php темы, оставить только gblocks frontend.js
- **Смотреть технические отступы (padding, margin, gap) в CSS-коде, не в браузере.** Фёдор явно запретил визуальную проверку через скриншоты/браузер для технических CSS-значений. Для этого есть grep/read_file по CSS файлам темы и плагинов. Исключение — визуальные проверки вёрстки (Critic) по команде. Если Фёдор спрашивает "какой padding у блока" — ответ из CSS кода, а не через браузер.
- **gbm-scroll (CSS scroll) vs gbm-slider (Swiper) — разная природа.** `slidesOffsetBefore/After` работает только в Swiper. Для `gbm-scroll`/`gbm-scroll-sm` отступ задаётся через CSS `padding-left/padding-right` на контейнере. Не путать. Диагностика: если "первый слайд от края" — для Swiper смотреть `slidesOffsetBefore`, для scroll — CSS `padding`.
