# `bento-grid-mobile` — CSS class для gbm-template

## Назначение

Класс сохраняет **десктопное количество колонок** на мобильном разрешении.
Без этого класса все Gutenberg-сетки схлопываются в 1 колонку на `<=767px`.

## Механизм

Не задаёт `grid-template-columns` сам — просто исключает элемент из мобильного
схлопывания через `:not(.bento-grid-mobile)`.

## Где объявлен

### Тема — `css/gutenberg-styles.css`
Внутри `@media (max-width: 767px)`:
```css
#primary .entry-content .is-layout-grid:not(.bento-grid-mobile) {
    grid-template-columns: minmax(0, 1fr);
}
#primary .entry-content .landing-grid-scroll.is-layout-grid:not(.bento-grid-mobile) {
    grid-template-columns: minmax(0, 1fr);
}
```

### Плагин BM Blocks — `style.css` и `editor.css`
Добавлять ТОЛЬКО если плагину нужно редакторское превью. Иначе достаточно
правила в теме.

## Как использовать

В редакторе Gutenberg → выбрать Group → в боковой панели «Дополнительно» →
«Дополнительные CSS-классы» → ввести `bento-grid-mobile`.

## С чем сочетается

- `scroll-row` — делает сетку горизонтально-прокручиваемой на мобильном
- `landing-grid-scroll` — добавляет gap для landing-сеток

```html
<!-- Пример: 3 колонки + слайдер на мобильном, колонки НЕ схлопываются -->
<div class="wp-block-group landing-grid-scroll scroll-row bento-grid-mobile">
```

## История

- Изначально был реализован неправильно: форсировал 1 колонку на десктопе (inline `grid-template-columns: 1fr`).
- Исправлен 12.07.2026: теперь использует `:not()` на мобильном правиле, сам не задаёт колонки.
