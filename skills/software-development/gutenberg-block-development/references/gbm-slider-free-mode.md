# gbm-slider-free — Swiper FreeMode Implementation

## Конфиг (frontend.js)

```javascript
} else if (el.classList.contains('gbm-slider-free')) {
    base.slidesPerView = 'auto';
    base.spaceBetween = 12;
    base.slidesOffsetBefore = 16;
    base.slidesOffsetAfter = 0;
    base.freeMode = true;
    base.freeModeMomentum = true;
    base.freeModeMomentumRatio = 1;
}
```

- `slidesOffsetBefore: 16` — отступ первого слайда (подогнан под padding мобильного Cover 24px через корректировку пользователем)
- Без breakpoints — во всех вьюпортах одинаковое поведение
- Без пагинации и навигации — `addSliderUI()` проверяет `config.freeMode`

## addSliderUI guard

```javascript
function addSliderUI(el, config) {
    if (config.freeMode) return; // ← freeMode не требует UI
    // ...
}
```

## CSS (frontend.css)

Стили те же, что для gbm-slider:

```css
@media (max-width: 781px) {
    .gbm-slider-free.swiper .swiper-slide {
        width: 75% !important;
    }
    .gbm-slider-free.swiper {
        width: 100vw !important;
        margin-left: calc(-50vw + 50%) !important;
        margin-right: calc(-50vw + 50%) !important;
        max-width: none !important;
        border-radius: 0 !important;
        overflow: hidden !important;
    }
}
```

## Регистрация в БД

Вставлено через PHP внутри контейнера (нет mysql CLI, `wp db query` не работает):

```php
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
// + core/group-grid, core/gallery
```

Режим появляется в выпадающем списке "Режим блока" в редакторе WordPress для Group, Group Grid и Gallery блоков.

## Создано

27.06.2026 — первый эксперимент с freeMode по запросу Фёдора.
