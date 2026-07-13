# `.bento-grid-mobile` — Keep Desktop Grid on Mobile

## Когда нужно

Блок-сетка (core/group с `is-layout-grid`) на мобильном схлопывается в 1 колонку. Нужно чтобы на мобильном сетка **сохраняла десктопное количество колонок** (вела себя как на десктопе).

## Механизм — `:not()` исключение из мобильного схлопывания

Класс `bento-grid-mobile` НЕ определяет `grid-template-columns` сам. Он просто **исключает** элемент из мобильного правила, которое схлопывает сетки в 1 колонку. Десктопные колонки задаются Gutenberg auto-generated `wp-container-*` классом.

В `@media (max-width: 767px)` все правила, которые схлопывают сетку в 1 колонку, используют `:not(.bento-grid-mobile)`:

```css
@media (max-width: 767px) {
    /* Все сетки → 1 колонка, КРОМЕ bento-grid-mobile */
    #primary .entry-content .is-layout-grid:not(.bento-grid-mobile),
    #primary .entry-content .wp-block-group.is-layout-grid:not(.bento-grid-mobile) {
        grid-template-columns: minmax(0, 1fr);
    }

    #primary .entry-content .landing-grid-scroll.is-layout-grid:not(.bento-grid-mobile) {
        grid-template-columns: minmax(0, 1fr);
    }
}
```

## Результат

| | Без класса | С `.bento-grid-mobile` |
|---|---|---|
| Десктоп (>767px) | N колонок (как задано) | N колонок |
| Мобильный (≤767px) | **1 колонка** (схлопнута) | **N колонок** (как на десктопе) |

## Как использовать в редакторе

1. Выбрать группу-сетку в Gutenberg
2. Боковая панель → Дополнительно → **Дополнительные CSS-классы**
3. Вписать `bento-grid-mobile`

## Где разместить CSS

- **Тема**: `gutenberg-styles.css` — внутри `@media (max-width: 767px)` добавить `:not(.bento-grid-mobile)` к правилам схлопывания
- **Плагин BM Blocks**: не требуется — класс ничего не добавляет сам, только исключает из mobile-правила темы

## Специфичность

Inline Gutenberg-стиль: `.wp-container-core-group-is-layout-*` — 0,0,1,0  
Тема mobile override: `#primary .entry-content .is-layout-grid` — 0,1,2,0 (побеждает Gutenberg)  
`:not(.bento-grid-mobile)` — той же специфичности, только исключает элемент из селектора
