# Mobile Full-Width Sliders & Scroll Block Fix

## Mobile Full-Width Sliders (100vw)

Требование Фёдора: слайдеры на мобильном должны идти на всю ширину экрана, «исчезать справа и слева только где заканчивается сам экран телефона, а не где блок».

### Approach A: Viewport-relative (general case)

Если `.entry-content` имеет известный `padding`, вычитаем его:

```css
@media (max-width: 781px) {
    .gbm-slider.swiper,
    .gbm-slider-2.swiper,
    .gbm-slider-3.swiper,
    .gbm-slider-mob.swiper {
        width: 100vw !important;
        margin-left: calc(-1 * (100vw - 100%) / 2) !important;
        border-radius: 0 !important;
    }
}
```

**Как это работает:**
- `width: 100vw` — ширина = вся ширина окна
- `margin-left: calc(-1 * (100vw - 100%) / 2)` — выравнивание: сдвигает блок влево на половину разницы между viewport и родительским контейнером
- `border-radius: 0` — убирает скругление по краям экрана (секции имеют radius-section: 20px)

### Approach B: Padding-aware (simpler, more reliable)

Когда контейнер `.entry-content` имеет фиксированный `padding` (например, `1rem` на мобильном):

```css
@media (max-width: 781px) {
    .gbm-slider.swiper,
    .gbm-slider-2.swiper,
    .gbm-slider-3.swiper,
    .gbm-slider-mob.swiper {
        margin-left: -1rem !important;
        margin-right: -1rem !important;
        width: calc(100% + 2rem) !important;
        max-width: none !important;
        border-radius: 0 !important;
    }
}
```

**Преимущества перед Approach A:**
- Не зависит от scrollbar (100vw включает ширину скроллбара, что может дать горизонтальный скролл)
- Проще и понятнее
- Надёжнее на разных устройствах

### Approach C: Sliders inside Cover blocks

Cover блоки уже имеют `alignfull` и растянуты на всю ширину. Слайдеры внутри них НЕ нужно вытягивать наружу — они уже внутри full-width контейнера:

```css
@media (max-width: 781px) {
    .wp-block-cover .gbm-slider.swiper,
    .wp-block-cover .gbm-slider-2.swiper,
    .wp-block-cover .gbm-slider-3.swiper,
    .wp-block-cover .gbm-slider-mob.swiper {
        margin-left: 0 !important;
        margin-right: 0 !important;
        width: 100% !important;
    }
}
```

## Scroll Blocks with Gutenberg __inner-container

### Проблема
Gutenberg оборачивает вложенные блоки в `<div class="wp-block-group__inner-container">`. CSS селектор `.gbm-scroll > *` берёт этот `__inner-container`, а не дочерние карточки. В результате скролл не работает — элемент `__inner-container` один и статичен.

### Фикс в CSS
```css
@media (max-width: 781px) {
    .gbm-scroll > .wp-block-group__inner-container,
    .gbm-scroll-sm > .wp-block-group__inner-container {
        display: flex !important;
        flex-wrap: nowrap !important;
        gap: 1rem;
        width: 100%;
    }

    /* Дочерние элементы inner-container = карточки скролла */
    .gbm-scroll > * > *,
    .gbm-scroll-sm > * > * {
        flex: 0 0 auto;
        scroll-snap-align: start;
    }

    /* Обычный скролл — 75% + видно край следующего */
    .gbm-scroll > * > * {
        width: 75%;
    }

    /* Мини-скролл — 40% */
    .gbm-scroll-sm > * > * {
        width: 40%;
    }
}
```

**Ключевые моменты:**
- `> .wp-block-group__inner-container` — явный селектор для Gutenberg wrapper
- `> * > *` — селектор для карточек внутри inner-container (работает и с Gutenberg, и без)
- Scroll-контейнер (родитель) остаётся `display: flex; overflow-x: auto` — он управляет скроллом

### Принцип: все GBM-режимы с вложенными блоками должны проверять __inner-container

| GBM-режим | Проблема | Фикс |
|---|---|---|
| `gbm-slider*` (Swiper JS) | `prepareSwiperDOM` берёт `el.children` → `__inner-container` | JS: `el.querySelector(':scope > .wp-block-group__inner-container')` |
| `gbm-scroll`, `gbm-scroll-sm` (CSS scroll) | `> *` берёт `__inner-container` | CSS: `> .wp-block-group__inner-container` + `> * > *` |
| `gbm-grid-2-mob` (CSS grid) | Grid работает на родителе, children = inner-container | Фикс не нужен — grid наследуется на детей |

### Cover + slider комбинация

Требование Фёдора: Cover блоки разных цветов (светло-серый, teal, тёмный) со слайдерами внутри + Cover с картинкой + синее наложение.

**Структура в Gutenberg:**
```
Cover (customOverlayColor="#f1f5f9", dimRatio=100)
  → __inner-container
    → h2 "Заголовок"
    → p "Описание"
    → Group (gbm-slider)
      → Card 1
      → Card 2
      → Card 3
```

**Ключевые моменты:**
- Cover должен быть достаточно высоким (`min-height`) чтобы вместить слайдер
- Слайдер внутри Cover работает без дополнительных фиксов — prepareSwiperDOM находит `__inner-container` и правильно разбирает детей
- Текст (заголовок + описание) размещается ДО слайдера, внутри того же Cover
- Разные цвета: светло-серый (#f1f5f9), teal (#0d9488), тёмный (#0f172a)
- Для Cover с картинкой: `customOverlayColor="#1e3a5f"` (тёмно-синий), `dimRatio=60`

### Approach D: slidesOffsetBefore / slidesOffsetAfter (FIRST SLIDE SPACING)

When sliders span `100vw`, the first slide starts at the pixel edge of the screen — Фёдор: "слайд начинается у самого края экрана и смотрится некрасиво".

**Fix in JS — Swiper config:**
```javascript
// Mobile config: add spacing before first / after last slide
base.slidesOffsetBefore = 24;   // 1.5rem gap before first slide
base.slidesOffsetAfter = 24;    // 1.5rem gap after last slide

// Desktop breakpoint: MUST reset to 0 explicitly
base.breakpoints[781] = {
    slidesPerView: 2,
    spaceBetween: 16,
    slidesOffsetBefore: 0,      // ← reset!
    slidesOffsetAfter: 0
};
```

**Правило:** `slidesOffsetBefore/After` задаётся в базовом (мобильном) конфиге. В breakpoint для десктопа — явно обнулить. Без обнуления offset останется на десктопе — Swiper не наследует/сбрасывает их автоматически из breakpoint.

Применять ко всем типам слайдеров: `gbm-slider`, `gbm-slider-2`, `gbm-slider-3`, `gbm-slider-mob`. Если у слайдера нет breakpoint (только мобильный), offset добавляется только в базовый конфиг.
