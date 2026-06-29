# GBM Slider Equal-Height Protocol

## Проблема

Карточки разного типа (bm-card-stack, wp-block-cover) внутри одного слайдера/сетки имеют разную высоту. Пользователь видит "прыгающие" карточки.

## Диагностика

```javascript
// Проверить высоты всех карточек в каждой секции
function verify() {
  var r = '';
  ['.gbm-slider','.gbm-slider-2','.gbm-slider-3',
   '.gbm-slider-mob','.gbm-scroll','.gbm-scroll-sm'].forEach(function(s) {
    var el = document.querySelector(s + '.swiper');
    if (!el) return;
    var ch = el.querySelectorAll(':scope > *');
    var h = [];
    for (var i=0;i<ch.length;i++) h.push(Math.round(ch[i].getBoundingClientRect().height));
    var ok = h.every(function(v) { return v === h[0]; });
    r += s + ' ' + JSON.stringify(h) + (ok ? ' ✅' : ' ❌') + '\n';
  });
  return r;
}
verify();
```

## Решение: Gutenberg Grid layout (предпочтительно)

Вместо CSS-правок — менять `layout` в post_content с flex на grid:

```diff
- <!-- wp:group {"className":"gbm-scroll swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
+ <!-- wp:group {"className":"gbm-scroll swiper","layout":{"type":"grid","columnCount":4}} -->
```

WordPress генерирует класс `.is-layout-grid` + `grid-template-columns: repeat(4, 1fr)`. Grid автоматически делает все ячейки одной высоты.

## Если нужно через CSS (Gutenberg layout недоступен)

```css
.gbm-scroll.swiper {  /* 2 класса > is-layout-flex */
    display: grid;
    grid-auto-flow: column;
    grid-auto-columns: 1fr;
    gap: var(--wp--style--block-gap, 1rem);
    align-items: stretch;  /* перебить is-layout-flex align-items:center */
}
```

## Питфоллы

1. **WordPress is-layout-flex имеет align-items:center** — при display:grid это ломает stretch. Добавлять `align-items: stretch` с тем же селектором.

2. **Cover блоки с inline min-height:250px** — grid stretch успешно задаёт `height` = row height. `!important` не нужен для растяжения. Cover будет 250+ если grid row > 250.

3. **browser_vision может врать** — визуально карточки выглядят разной высоты из-за разных фонов/теней/градиентов, но `browser_console` показывает одинаковые значения. Доверять console, vision использовать как дополнительную проверку.

4. **5 карточек в grid 4 колонки** — 5-я уходит во вторую строку. `grid-auto-rows: 1fr` сделает обе строки равной высоты.

## Мобильная версия

На мобильном (< 782px) frontend.js плагина gblocks-block-modes сам преобразует DOM в Swiper. CSS-изменения для десктопа не влияют на мобильный вид.

Для равной высоты на мобильном — нужно добавлять отдельные CSS-правила под `@media (max-width: 781px)`.

```css
@media (max-width: 781px) {
    .gbm-scroll > *,
    .gbm-scroll-sm > * {
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    /* Cover нужно !important — inline min-height */
    .gbm-scroll .wp-block-cover,
    .gbm-scroll-sm .wp-block-cover {
        min-height: 100% !important;
    }
}
```

## Питфолл: bm-card-stack в cards.css темы — нет селектора для gbm-scroll

**Проблема (28.06.2026):** В `cards.css` темы есть правило `height: 100%; display: flex; flex-direction: column;` для `.gbm-slider .bm-card-stack`, `.gbm-slider-2 .bm-card-stack` и т.д. — **но нет для `.gbm-scroll .bm-card-stack` и `.gbm-scroll-sm .bm-card-stack`**.

Это значит, что bm-card-stack без картинки внутри gbm-scroll не растягивается на высоту контейнера.

**Фикс — добавить в cards.css:**
```css
.gbm-scroll .bm-card-stack,
.gbm-scroll-sm .bm-card-stack {
    height: 100%;
    display: flex;
    flex-direction: column;
}
.gbm-scroll .bm-card-stack .card-body,
.gbm-scroll-sm .bm-card-stack .card-body {
    flex: 1;
    display: flex;
    flex-direction: column;
}
```
