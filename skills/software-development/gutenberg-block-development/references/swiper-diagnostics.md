# Swiper Diagnostics — "все слайды видны сразу" и другие проблемы

## Причина: Swiper не инициализирован

### Проверка в консоли браузера
```javascript
// Количество инициализированных Swiper
document.querySelectorAll('.swiper.swiper-initialized').length;
// vs количество gbm-slider элементов
document.querySelectorAll('[class*="gbm-slider"]').length;
```

Если 0 initialized / N total — Swiper не запустился.

### Возможные причины

| Причина | Проверка | Фикс |
|---|---|---|
| JS файл не загружен (404) | Network tab → frontend.js | Проверить enqueue в PHP, filemtime |
| SyntaxError в frontend.js | Browser console | Проверить JS через ESLint/валидатор |
| `window.Swiper` не определён | `typeof Swiper` → undefined | CDN не загрузился; проверить URL в enqueue |
| DOMContentLoaded не сработал | — | init вызвать вручную: `initAll()` |
| Селектор не совпадает | `document.querySelectorAll('.gbm-slider')` → 0 | Класс на блоке не добавлен — проверить GBM режим в редакторе |

## Причина: slidesPerView не тот

### Проверка
```javascript
Array.from(document.querySelectorAll('[class*="gbm-slider"].swiper-initialized')).map(el => {
    const s = el.swiperInstance || el.swiper;
    return {
        class: el.className.match(/gbm-slider[^\s]*/)[0],
        slidesPerView: s?.params?.slidesPerView,
        activeIndex: s?.activeIndex
    };
});
```

### Вероятные причины

| slidesPerView | Причина |
|---|---|
| `'auto'` | Базовый конфиг (мобильный) — должен быть с CSS `width: 75%` |
| `1`, `2`, `3` | Breakpoint сработал (десктоп ≥ 781px) |
| `5` (все слайды) | Breakpoint не сработал, или slidesPerView равен количеству слайдов |

## Причина: overflow: visible (не hidden)

### Проверка
```javascript
const s = document.querySelector('.gbm-slider.swiper-initialized');
window.getComputedStyle(s).overflow;
```

Если `visible` — Swiper не прячет неактивные слайды. На десктопе это может быть нормально (слайды наложены друг на друга через translateX), но на мобильном обязательно `overflow: hidden`.

### CSS провайдеры overflow
```css
/* Тема: theme/slider.css — не загружается, если не enqueue-нут */
.swiper { overflow: hidden; }

/* Плагин: frontend.css — только на мобильном */
@media (max-width: 781px) {
    .gbm-slider.swiper { overflow: hidden !important; }
}
```

## Причина: CSS width: auto !important на десктопе

```css
/* ❌ Если здесь стоит width: auto !important — !important перебивает inline-расчёт Swiper */
@media (min-width: 782px) {
    .gbm-slider-2.swiper .swiper-slide { width: auto !important; }
}
```

### Проверка
```javascript
Array.from(document.querySelectorAll('.gbm-slider-2.swiper .swiper-slide')).map(sl => {
    return { w: sl.offsetWidth, computedW: getComputedStyle(sl).width };
});
```
Если computedW = "auto" или "100%" вместо inline-пикселей — CSS перебил Swiper.

## Диагностика: "первый слайд от края"

### Для Swiper (gbm-slider*)
```javascript
const s = document.querySelector('.gbm-slider.swiper-initialized');
const params = (s.swiperInstance || s.swiper).params;
`slidesOffsetBefore=${params.slidesOffsetBefore}, slidesOffsetAfter=${params.slidesOffsetAfter}, window=${window.innerWidth}px`;
```

Если slidesOffsetBefore = 0 на мобильном — не сбрасывать в breakpoint на мобилку (breakpoint = min-width, применяется на >= 781px).

### Для CSS scroll (gbm-scroll, gbm-scroll-sm)
```css
/* Отступ задаётся через CSS, не через Swiper */
@media (max-width: 781px) {
    .gbm-scroll { padding-left: 1.5rem; }
}
```
Смотреть в frontend.css плагина.

## Сбор полной диагностики (одна копипаста)

```javascript
(function() {
    const sliders = document.querySelectorAll('[class*="gbm-slider"]');
    const info = Array.from(sliders).map(el => {
        const s = el.swiperInstance || el.swiper;
        const cls = (el.className.match(/gbm-slider[^\s]*/) || ['?'])[0];
        const style = window.getComputedStyle(el);
        return {
            class: cls,
            initialized: el.classList.contains('swiper-initialized'),
            slidesPerView: s ? s.params.slidesPerView : null,
            slidesCount: s ? s.slides.length : null,
            slidesOffsetBefore: s ? s.params.slidesOffsetBefore : null,
            slidesOffsetAfter: s ? s.params.slidesOffsetAfter : null,
            overflow: style.overflow,
            width: el.offsetWidth + 'px',
            windowWidth: window.innerWidth + 'px',
        };
    });
    console.table(info);
})();
```
