# Swiper Pagination в стиле Яндекс.Дзен

Замена стандартных кругов-буллетов Swiper на горизонтальные полоски, как в Яндекс.Дзене.

## CSS (для Additional CSS или файла темы)

```css
/* Пагинация — полоски (стиль Яндекс.Дзен) */
.gbm-slider.swiper .swiper-pagination,
.gbm-slider-2.swiper .swiper-pagination,
.gbm-slider-3.swiper .swiper-pagination,
.gbm-slider-mob.swiper .swiper-pagination {
    position: relative;
    margin-top: 1rem;
    display: flex;
    justify-content: center;
    gap: 6px;
}

.gbm-slider.swiper .swiper-pagination-bullet,
.gbm-slider-2.swiper .swiper-pagination-bullet,
.gbm-slider-3.swiper .swiper-pagination-bullet,
.gbm-slider-mob.swiper .swiper-pagination-bullet {
    width: 24px;
    height: 3px;
    border-radius: 2px;
    background: var(--wp--preset--color--accent, #0d9488);
    opacity: 0.3;
    transition: width 0.3s ease, opacity 0.3s ease;
    border: none;
}

.gbm-slider.swiper .swiper-pagination-bullet-active,
.gbm-slider-2.swiper .swiper-pagination-bullet-active,
.gbm-slider-3.swiper .swiper-pagination-bullet-active,
.gbm-slider-mob.swiper .swiper-pagination-bullet-active {
    width: 40px;
    opacity: 1;
}
```

## Что делает

- Заменяет круги (8×8px) на горизонтальные полоски (24×3px)
- Активная полоска шире (40px) и непрозрачная
- Неактивные — полупрозрачные (0.3)
- Плавная анимация ширины при смене слайда
- Размещение по центру под слайдером (justify-content: center)
- Цвет — акцентный цвет темы (CSS-переменная)

## Когда применять

- Слайдеры на лендингах и сайтах услуг
- Когда нужна минималистичная, ненавязчивая пагинация
- Мобильные карусели (полоски занимают меньше места по высоте)
