# GBM Slider Equal-Height Cards — Debug Session (28.06.2026)

## Проблема
Карточки разного типа (bm-card-stack с картинкой, bm-card-stack без картинки, wp-block-cover) в слайдерах (gbm-slider, gbm-scroll) имеют разную высоту.

## Корень
1. **flex-row + height:100%** — циклическая зависимость: контейнер auto, 100% от auto = auto
2. **WordPress is-layout-flex** с `align-items: center` — перебивает stretch
3. **inline min-height:250px** на Cover блоках — не перебить без !important (но в grid не мешает)

## Решение (десктоп ≥782px)

### gbm-slider-mob — CSS Grid (в frontend.css, уже было):
```css
@media (min-width: 782px) {
    .gbm-slider-mob.swiper {
        display: grid !important;
        grid-template-columns: repeat(3, 1fr) !important;
    }
    .gbm-slider-mob .swiper-wrapper {
        display: contents !important;
    }
}
```

### gbm-scroll / gbm-scroll-sm — Gutenberg Grid layout в post_content:
```diff
- "layout":{"type":"flex","flexWrap":"nowrap"}
+ "layout":{"type":"grid","columnCount":4}
```

WordPress добавляет `.is-layout-grid` + `grid-template-columns: repeat(4, 1fr)`. Если карточек > columnCount, создаётся вторая строка — нужно `grid-auto-rows: 1fr` или `min-height:0 !important` на Cover.

### Покрытие Cover блоков (для 2+ строк):
```css
.gbm-scroll.swiper.is-layout-grid .wp-block-cover {
    min-height: 0 !important;
    height: 100%;
}
.gbm-scroll.swiper.is-layout-grid {
    grid-auto-rows: 1fr;
}
```

## Проверка
```javascript
function verifyHeights() {
  ['.gbm-slider','.gbm-slider-2','.gbm-slider-3',
   '.gbm-slider-mob','.gbm-scroll','.gbm-scroll-sm'].forEach(function(s) {
    var el = document.querySelector(s + '.swiper');
    if (!el) return;
    var ch = el.querySelectorAll(':scope > *');
    var h = [];
    for (var i=0;i<ch.length;i++) h.push(Math.round(ch[i].getBoundingClientRect().height));
    var ok = h.every(function(v) { return v === h[0]; });
    console.log(s, JSON.stringify(h), ok ? 'OK' : 'DIFF');
  });
}
verifyHeights();
```

## Ошибки, которые были допущены
1. Правка CSS в боевом файле через PHP str_replace — легко ошибиться с экранированием → испорченный CSS → пустая страница
2. Два программиста-субагента добавили !important везде — пришлось откатывать к бэкапу и делать заново
3. browser_vision даёт неточный анализ высот — верить browser_console, vision только для отсутствия битых блоков

## Бэкапы
- frontend.css: `frontend.css.bak.1782653626` (оригинал 10458 bytes)
- post_content: не было отдельного бэкапа — первый раз сохранять!
