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

## Swiper config tuning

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
| "Первый слайд с отступом, остальные — прижаты к краю" | CSS `padding-left` на `:first-child` вместо Swiper-параметров | Использовать `slidesOffsetBefore: 24` + `slidesOffsetAfter: 24` в Swiper config |
| "Все слайды видны сразу, слайдер не листается" | `overflow: visible` на контейнере (из-за CSS-подхода к padding) | Вернуть `overflow: hidden`, использовать `slidesOffsetBefore/After` |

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

## 📦 Content patterns (hero, typography, lists, tables)

See `references/gutenberg-content-patterns.md` for reusable Gutenberg block markup:
- **6 Hero formats**: text+image split, image background, text+stats grid, dark+numbers, light split, CTA gradient
- **Typography**: all 6 heading levels with responsive `clamp()` sizes, 4 paragraph sizes
- **Styled lists**: checkmark list (✓) and numbered circles with CSS counter
- **Responsive table**: horizontal scroll on mobile via `.bm-table-wrap` wrapper

## Pitfalls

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
- **File deployment to Docker containers**: use `cat localfile | ssh host "docker exec -i container sh -c 'cat > /path/in/container'"` — `docker cp` from SSH pipe doesn't work reliably
- **SSH heredoc + quotes**: `ssh host "cat > file << \"DELIM\""` strips ALL quotes from the content (single AND double quotes in JS/PHP become bare identifiers). Never pass JS/PHP via heredoc over SSH. Always write the file locally, then `cat localfile | ssh host "..."` or use Python with proper escaping. Example of the bug: `'use strict'` becomes `use strict`, `'swiper'` becomes `swiper`, causing SyntaxError.
- **DB updates without mysql CLI**: use `php -r 'global $wpdb; require "/var/www/html/wp-load.php"; $wpdb->update(...)'` inside the container — works even when `wp db query` fails due to missing mysql binary
- **WP-CLI content update**: `--post_content-file` may produce empty content — use `CONTENT=$(cat file) && wp post update N --post_content="$CONTENT"` instead
- **GBM rename pitfall**: when renaming a mode class, update BOTH the `newClasses` map in editor.js AND the `$migrations` map in PHP — otherwise existing posts lose their mode
- **Conflicting theme slider.js**: если в теме WordPress есть свой `slider.js`, который ищет `.swiper` через `document.querySelectorAll('.swiper')` и создаёт Swiper поверх существующего — он перебивает конфигурацию gblocks. Симптомы: `loop: true` (вместо `false`), autoplay включается, breakpoints ломаются. Фикс: закомментировать enqueue theme slider.js в functions.php темы, оставить только gblocks frontend.js
- **CSS padding-блоки-дубликаты**: не должно быть нескольких `@media`-блоков с разными `padding-left/right` на `.swiper-slide:first-child` — последний перебивает предыдущие. Начинать всегда с чистого листа — `slidesOffsetBefore/After` в JS, никаких CSS-костылей на слайдах
