# Swiper Breakpoints & Common Pitfalls (GBM Plugin)

## Breakpoints direction

Swiper breakpoints are **MIN-width triggers**. The base config is the mobile default; breakpoints override for larger screens.

```javascript
// RIGHT: mobile-first
base.slidesPerView = 1;                     // mobile: 1 slide
base.breakpoints[781] = { slidesPerView: 3 }; // desktop: 3 slides
```

Do NOT swap this — setting base = desktop with a mobile override breakpoint will break slider-2 and slider-3 (showing 1 slide on desktop).

## UI element order

1. Add `.swiper` class to the container
2. Run `prepareSwiperDOM(el)` — wraps all children in `.swiper-wrapper`, adds `.swiper-slide`
3. Run `addSliderUI(el, config)` — creates pagination, prev/next buttons AFTER wrapper
4. Call `new Swiper(el, config)`

If step 3 runs before step 2, UI elements get trapped inside `.swiper-wrapper` as extra `.swiper-slide` elements.

## CSS Grid conflict

WordPress applies `is-layout-grid` with `display: grid` on block groups. When Swiper initializes (adds `.swiper` class), CSS must override:

```css
.gbm-slider.swiper,
.gbm-slider-2.swiper,
.gbm-slider-3.swiper {
    display: block !important;
    grid-template-columns: none !important;
}
```

Without this, the grid layout overrides Swiper's layout and slides appear compressed into columns.

## ⚠️ WordPress theme overrides Swiper's internal CSS (CRITICAL — silent failure)

The theme (Twenty Twenty-Five and similar FSE themes) overrides TWO critical Swiper CSS properties:

| Свойство | Что даёт Swiper | Что даёт тема | Результат |
|---|---|---|---|
| `.swiper-wrapper` display | `flex` | `block` | 🚫 Слайды не листаются (все видны сразу колонкой) |
| `.swiper-slide` flex-shrink | `0` | `1` | 🚫 Слайды сжимаются в ширину, накладываются друг на друга |

**Оба переопределения происходят без видимых ошибок.** Swiper инициализируется без эксепшенов (`swiper-initialized`, `swiper-horizontal` классы есть), но `transform: translate3d()` не применяется. Пользователь видит все слайды одновременно и говорит «они все вместе скролятся налево» или «слайды прилипли друг к другу».

**Фикс:** добавить `!important` на оба свойства с достаточной специфичностью:

```css
.gbm-slider.swiper .swiper-wrapper,
.gbm-slider-2.swiper .swiper-wrapper,
.gbm-slider-3.swiper .swiper-wrapper,
.gbm-slider-mob.swiper .swiper-wrapper {
    display: flex !important;
    width: 100% !important;
}

.gbm-slider.swiper .swiper-slide,
.gbm-slider-2.swiper .swiper-slide,
.gbm-slider-3.swiper .swiper-slide,
.gbm-slider-mob.swiper .swiper-slide {
    flex-shrink: 0 !important;
    height: auto !important;
}
```

**Диагностика:** в browser_console проверить `getComputedStyle(wrapper).display` — должно быть `"flex"`, а `getComputedStyle(slide).flexShrink` — `"0"`.

## Partial reveal pattern (мобильный — 75%, десктоп — полная ширина/колонки)

Требование пользователя: на мобильном слайд занимает ~75% контейнера, чтобы был виден край следующего слайда («видно, что это слайдер»).

**Swiper config:**

```javascript
// Mobile: auto (CSS управляет шириной 75%)
// Desktop: N колонок (Swiper управляет шириной)
function getSwiperConfig(el) {
    if (el.classList.contains('gbm-slider')) {
        return {
            slidesPerView: 'auto',       // mobile: CSS width 75%
            spaceBetween: 12,
            breakpoints: {
                781: { slidesPerView: 1, spaceBetween: 0 }  // desktop: full width
            }
        };
    }
    if (el.classList.contains('gbm-slider-2')) {
        return {
            slidesPerView: 'auto',       // mobile: CSS width 75%
            spaceBetween: 12,
            breakpoints: {
                781: { slidesPerView: 2, spaceBetween: 16 } // desktop: 2 kolonki
            }
        };
    }
    if (el.classList.contains('gbm-slider-3')) {
        return {
            slidesPerView: 'auto',       // mobile: CSS width 75%
            spaceBetween: 12,
            breakpoints: {
                781: { slidesPerView: 3, spaceBetween: 16 } // desktop: 3 kolonki
            }
        };
    }
}
```

**CSS:**

```css
/* Default (all): mobile partial reveal 75% */
.gbm-slider.swiper .swiper-slide,
.gbm-slider-2.swiper .swiper-slide,
.gbm-slider-3.swiper .swiper-slide,
.gbm-slider-mob.swiper .swiper-slide {
    width: 75% !important;
}

/* Desktop: single slider = 100%, multi-sliders = Swiper manages */
@media (min-width: 782px) {
    .gbm-slider.swiper .swiper-slide {
        width: 100% !important;
    }
    /* Multi-sliders: НЕ ставить width — Swiper управляет через inline style */
    /* .gbm-slider-2.swiper .swiper-slide { width: auto !important; }  ← НЕ НАДО */
}
```

### ⚠️ width: auto !important — разрывает расчёт Swiper

```css
/* 🚫 НЕВЕРНО — ломает multi-slider на десктопе */
@media (min-width: 782px) {
    .gbm-slider-2.swiper .swiper-slide {
        width: auto !important;
    }
}
```

`!important` перебивает inline-стиль, который Swiper вычисляет для slidesPerView: N. Вместо ширины 314px (645/2−gap) слайд получает `auto` = естественную ширину контента (может быть 709px — шире контейнера). Слайды не помещаются в видимую область.

**Правильное решение:** не ставить `width` вообще для multi-slider на десктопе. Swiper сам проставит inline `width: 314px` через свой расчёт. Единственный селектор с `!important` должен быть на мобильный partial reveal (75%), а на десктопе ему ничего не противостоит — Swiper побеждает по каскаду.

## Full CSS cascade example

```css
/* 1. Всегда: flex на wrapper */
.gbm-slider.swiper .swiper-wrapper { display: flex !important; }

/* 2. Всегда: не сжимать слайды */
.gbm-slider.swiper .swiper-slide { flex-shrink: 0 !important; }

/* 3. Одиночный слайдер: вся ширина */
.gbm-slider.swiper .swiper-slide { width: 100% !important; }

/* 4. Multi-slider: width не задаём — Swiper управляет */

/* 5. Mobile override: partial reveal */
@media (max-width: 781px) {
    .gbm-slider.swiper .swiper-slide,
    .gbm-slider-2.swiper .swiper-slide,
    .gbm-slider-3.swiper .swiper-slide {
        width: 75% !important;
    }
}

/* 6. Desktop: single slider full width (перебивает 75%) */
@media (min-width: 782px) {
    .gbm-slider.swiper .swiper-slide { width: 100% !important; }
    /* Multi-slider: ничего — Swiper сам */
}
```

## WP container specificity

WordPress generates:
```css
.wp-container-core-group-is-layout-xxx { grid-template-columns: repeat(4, minmax(0px, 1fr)); }
```

To override for mobile grid modes (e.g. gbm-grid-2-mob), use `body .classname` inside `@media`:
```css
@media (max-width: 781px) {
    body .gbm-grid-2-mob {
        grid-template-columns: repeat(2, 1fr) !important;
    }
}
```

`body .classname` = 2 class selectors vs WP's 1, which wins the specificity battle even with `!important`.

## Diagnostic table: user complaints → Swiper fixes

| Пользователь говорит... | Причина | Фикс |
|---|---|---|
| «Все слайды скролятся вместе налево» | `slidesPerGroup` не установлен (по умолчанию = slidesPerView) | `slidesPerGroup: 1` |
| «Слайды бесконечно прокручиваются, не должны» | `loop: true` | `loop: false` (текущее требование Фёдора) |
| «Не могу отскроллить обратно» | `loop: false` | `loop: true` (если нужно бесконечно) |
| «На десктопе показывает 1 слайд вместо 3» | breakpoints перевёрнуты (mobile override на десктопе) | base=mobile, breakpoint=desktop |
| «Слайдер не работает на мобильном, на десктопе ок» | gbm-slider-mob init не проверяет ширину экрана | init только при innerWidth < 781 |
| «Контейнер дёргается при переключении» | autoHeight: true | autoHeight: false |
| «Слайды прилипли друг к другу, нет gap» | Тема перебивает `display: flex` на `.swiper-wrapper` | `display: flex !important` + `flex-shrink: 0 !important` |
| «На мобильном не видно что это слайдер — все слайды видны сразу на всю ширину» | Нет partial reveal (slidesPerView:'auto' + CSS 75%) | `slidesPerView:'auto'` + `width:75% !important` на mobile |

## Diagnostic workflow: Slider not working (browser console)

When a user reports a slider issue, follow this browser console diagnostic flow:

```javascript
// Step 1 — Is Swiper initialized?
document.querySelector('.gbm-slider').classList.contains('swiper-initialized')
// → false: JS error (check console), Swiper CDN failed, or init threw

// Step 2 — Is wrapper layout correct?
getComputedStyle(document.querySelector('.gbm-slider .swiper-wrapper')).display
// → "block": theme overrides Swiper's flex → add display:flex !important

// Step 3 — Is slide flex-shrink correct?
getComputedStyle(document.querySelector('.gbm-slider .swiper-slide')).flexShrink
// → "1": theme overrides → add flex-shrink:0 !important

// Step 4 — Slide width vs container (for multi-sliders)
var el = document.querySelector('.gbm-slider-2.swiper');
var slide = el.querySelector('.swiper-slide');
[parseInt(getComputedStyle(el).width), parseInt(getComputedStyle(slide).width)]
// → slide > container: CSS width:auto !important broke Swiper's calc → remove !important

// Step 5 — Check Swiper params
el.swiperInstance.params  // slidesPerView, spaceBetween, slidesPerGroup, loop
```

## gbm-slider-mob lifecycle

Only init Swiper when `window.innerWidth < 781`. On resize back above 781, destroy the Swiper instance and restore the original DOM (unwrap children from `.swiper-wrapper`, remove `.swiper-slide`, remove UI elements).

```javascript
function initGbmSliderMob() {
    document.querySelectorAll('.gbm-slider-mob').forEach(function(el) {
        if (window.innerWidth >= 781) return;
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
        if (el._swiper) { el._swiper.destroy(true, true); delete el._swiper; }
        var wrapper = el.querySelector('.swiper-wrapper');
        if (wrapper) {
            while (wrapper.firstChild) el.insertBefore(wrapper.firstChild, wrapper);
            el.removeChild(wrapper);
        }
        el.classList.remove('swiper');
        el.querySelectorAll('.swiper-pagination, .swiper-button-next, .swiper-button-prev, .swiper-slide').forEach(
            function(ui) { if (ui) ui.classList.remove('swiper-pagination', 'swiper-button-next', 'swiper-button-prev', 'swiper-slide'); }
        );
    });
}
```
