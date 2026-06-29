# GBM-Slider-Mob: Desktop Grid Debugging

## Контекст (сессия 28.06.2026)

Пользователь Фёдор сообщил, что gbm-slider-mob показывает 4 слайда вместо 3 на мобильном.
После удаления `::after` из CSS (фикс через `fix_minimal.php`) проблема сохранялась.

## Корень проблемы

**`::after` на `.swiper-wrapper`** создаёт 4-й слайд в Swiper на мобильном.
Swiper интерпретирует псевдоэлементы внутри wrapper как слайды.

**Фикс:** убрать `gbm-slider-mob` из селектора `::after`.
Делать отступ последнего слайда через JS-параметр `slidesOffsetAfter`, а не CSS псевдоэлемент.

## Ключевой нюанс: JS не работает на десктопе для gbm-slider-mob

`frontend.js` → `getSwiperConfig(el)`:
```javascript
} else if (el.classList.contains('gbm-slider-mob')) {
    if (window.innerWidth >= MOBILE_BREAKPOINT) return null;  // <-- 782px
    ...
}
```

На десктопе (>=782px) возвращает `null` → `initSlider` выходит раньше `prepareSwiperDOM`.
**Следствие:**
- `.swiper-wrapper` и `.swiper-slide` классы НЕ СУЩЕСТВУЮТ в DOM на десктопе
- CSS-правила `.gbm-slider-mob .swiper-wrapper { display: contents }` — мёртвый код
- CSS-правила `.gbm-slider-mob .swiper-slide { width: auto }` — мёртвый код

**Вывод:** Для стилизации `gbm-slider-mob` на десктопе нужно таргетить РЕАЛЬНЫЙ DOM:
```css
.gbm-slider-mob.swiper  /* сам контейнер — display: grid */
.gbm-slider-mob.swiper > *  /* прямые дети (3 карточки) */
.gbm-slider-mob.swiper > .wp-block-group,
.gbm-slider-mob.swiper > .wp-block-cover
```

## Опасность: `is-layout-flex` + `align-items: center`

WordPress Group с `layout: flex` получает `.is-layout-flex { align-items: center }`.
Даже при `display: grid` на родителе, если `align-items` не переопределён — дети центрируются по вертикали, а не stretch.

**Фикс:** явно `align-items: stretch` в медиа-запросе.
Без `!important` — достаточно 2+ классов в селекторе.

## Протокол диагностики

```javascript
// 1. Сколько DOM-детей?
document.querySelector('.gbm-slider-mob').children.length  // должно быть 3

// 2. Есть ли swiper-wrapper?
!!document.querySelector('.gbm-slider-mob .swiper-wrapper')  // false на десктопе

// 3. Computed стили (gridTemplateColumns возвращает РАЗРЕШЁННЫЕ px, не 1fr)
getComputedStyle(document.querySelector('.gbm-slider-mob')).gridTemplateColumns
// → "592px 272px 272px" (пытаться интерпретировать как 1fr 1fr 1fr)

// 4. Размеры и классы каждого ребёнка
var el = document.querySelector('.gbm-slider-mob');
var r = [];
for (var i = 0; i < el.children.length; i++) {
  var c = el.children[i];
  r.push({idx:i, cls:c.className, w:c.offsetWidth, h:c.offsetHeight});
}
JSON.stringify(r);

// 5. После симуляции мобильной инициализации — проверить слайды
var w = el.querySelector('.swiper-wrapper');
if (w) w.children.length;  // должно быть 3
```

## Примечание: `getComputedStyle(gridTemplateColumns)`

Возвращает разрешённые значения в пикселях (напр. `"592px 272px 272px"`), даже если в CSS написано `repeat(3, 1fr)`. Это нормальное поведение браузера. Не путать с неправильным CSS.

Чтобы проверить, что реально написано в CSS — смотреть в файл стилей, а не computed style.

## Важные выводы для future sessions

1. `::after` на `.swiper-wrapper` = гарантированный лишний слайд
2. `gbm-slider-mob` на десктопе — это RAW DOM без Swiper-трансформации
3. CSS-правила для `.swiper-*` классов на десктопе — мёртвый код для gbm-slider-mob
4. `align-items` от WordPress перебивает grid-stretch — всегда проверять
5. `browser_navigate` может кешировать — использовать URL-параметр `?t=N` для cache-busting
