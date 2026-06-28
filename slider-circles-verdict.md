# Вердикт: Белые круги в слайдерах wp-demo

## Источник проблемы: **Swiper navigation buttons (`.swiper-button-prev` / `.swiper-button-next`)**

### Полное совпадение с описанием

Элемент | Описание пользователя | Фактические CSS-свойства
---|---|---
Форма | «два белых круга» | `border-radius: 50%` (круглые)
Цвет | «белые» | `background: rgba(255,255,255,0.9)` (белый с лёгкой прозрачностью)
Рамка | «с серой рамкой» | `box-shadow: 0 2px 8px rgba(0,0,0,0.12)` (серая тень по контуру, визуально выглядит как рамка)
Количество | «два» | Ровно 2: `.swiper-button-prev` + `.swiper-button-next`
Размер | круги | `width: 40px; height: 40px` (40px круги)

### Почему они появляются в левом нижнем углу?

1. На мобильных (`< 782px`) слайдер растягивается на `100vw` с `overflow: hidden`
2. Swiper изначально позиционирует кнопки абсолютно (`top: 50%`), но из-за `overflow: hidden` и особенностей layout внутри `.wp-block-group` они могут смещаться или обрезаться
3. При ошибке инициализации Swiper (или частичной инициализации) кнопки остаются в потоке документа как обычные `<div>` и оказываются **под карточками** в левой части

### Вторичная проблема: pagination bullets

Помимо навигационных кнопок, **пагинационные буллиты** (`swiper-pagination-bullet`) тоже отображались некорректно:

- Swiper по умолчанию создаёт круглые 8px буллиты с `background: #000; opacity: 0.2`
- Плагин `gblocks-block-modes` переопределяет фон на `var(--wp--preset--color--accent, #0d9488)` с `opacity: 0.4`
- Переменная `--wp--preset--color--accent` **НЕ ОПРЕДЕЛЕНА** на странице (отсутствует в `:root`), используется fallback `#0d9488` (бирюзовый)
- Ни плагин, ни тема **НЕ устанавливают `border: none`**, поэтому при определённых условиях отображается браузерный дефолтный border

### Уже применённый фикс (Additional CSS)

В `wp-custom-css` (Дополнительные стили в кастомайзере) уже добавлен фикс:

```css
/* Пагинация — полоски (стиль Яндекс.Дзен) */
.gbm-slider.swiper .swiper-pagination-bullet {
    width: 24px !important;
    height: 3px !important;
    border-radius: 2px !important;
    background: var(--wp--preset--color--accent, #0d9488) !important;
    opacity: 0.3 !important;
    transition: width 0.3s ease, opacity 0.3s ease !important;
    border: none !important;
}
```

Этот фикс:
- ✅ Меняет круглые буллиты на полоски
- ✅ Убирает border
- ❌ **НЕ затрагивает навигационные кнопки** (prev/next)
- ❌ Не определяет `--wp--preset--color--accent`

### Рекомендация по исправлению

**Вариант A — полностью убрать навигационные кнопки** (рекомендуется для UX, если слайдер auto-scroll или swipe):

```css
/* Скрыть навигационные кнопки Swiper */
.gbm-slider.swiper .swiper-button-next,
.gbm-slider.swiper .swiper-button-prev,
.gbm-slider-2.swiper .swiper-button-next,
.gbm-slider-2.swiper .swiper-button-prev,
.gbm-slider-3.swiper .swiper-button-next,
.gbm-slider-3.swiper .swiper-button-prev,
.gbm-slider-mob.swiper .swiper-button-next,
.gbm-slider-mob.swiper .swiper-button-prev {
    display: none !important;
}
```

**Вариант B — переопределить стиль навигационных кнопок:**

```css
/* Убрать фон/тень, если кнопки нужны */
.gbm-slider.swiper .swiper-button-next,
.gbm-slider.swiper .swiper-button-prev,
.gbm-slider-2.swiper .swiper-button-next,
.gbm-slider-2.swiper .swiper-button-prev,
.gbm-slider-3.swiper .swiper-button-next,
.gbm-slider-3.swiper .swiper-button-prev,
.gbm-slider-mob.swiper .swiper-button-next,
.gbm-slider-mob.swiper .swiper-button-prev {
    background: var(--c-primary) !important;
    box-shadow: none !important;
    opacity: 0.8 !important;
}
```

**Вариант C — определить CSS-переменную accent (чтобы буллиты корректно отображались):**

В дополнительных стилях:
```css
:root {
    --wp--preset--color--accent: #0d9488;
}
```

### Детали исследования

**Файлы плагина (через Docker):**
- `/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css`
- `/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.js`

**Файлы темы:**
- `/var/www/html/wp-content/themes/bm-theme/assets/css/slider.css`
- `/var/www/html/wp-content/themes/bm-theme/assets/css/cards.css`
- `/var/www/html/wp-content/themes/bm-theme/assets/css/variables.css`

**Swiper:** v11, загружается с CDN `https://cdn.jsdelivr.net/npm/swiper@11/css/swiper.min.css`

**Страница:** http://91.132.57.16:8095/тестовая-новый-старт/ (разделы 7-9)
