# Full-width / Wide alignment support for classic WordPress themes

Когда cover-блок с `align="full"` не растягивается на всю ширину экрана — тема не объявила поддержку wide/full alignment и не имеет CSS для `.alignfull`.

## Два шага

### Шаг 1 — `add_theme_support('align-wide')` в functions.php

Без этого WP не добавляет классы `alignfull`/`alignwide` к блокам на фронтенде, и кнопки выравнивания не показываются в редакторе.

```php
add_theme_support( 'align-wide' );
```

Добавить можно через Theme Editor (curl) — см. `references/theme-editor-via-curl.md`.

### Шаг 2 — CSS для `.alignfull` / `.alignwide`

Без CSS блоки остаются в рамках контейнера `.site-shell` / `.entry-content`.

#### Базовый вариант (все блоки, не только cover)

```css
.alignfull {
    margin-left: calc(-100vw / 2 + 100% / 2);
    margin-right: calc(-100vw / 2 + 100% / 2);
    max-width: 100vw;
    width: 100vw;
}
.alignwide {
    margin-left: calc(-25% + 50%);
    margin-right: calc(-25% + 50%);
    max-width: var(--site-shell-max, 1180px);
    width: calc(100vw - 40px);
}
```

#### 3 режима для cover-блока (None / Wide / Full)

По просьбе пользователя — cover-блок может вести себя по-разному в зависимости от выбранного alignment:

| Режим | Блок (фон) | Контент внутри |
|-------|-----------|---------------|
| None | ширина контента (~720px) | внутри блока |
| Wide | на всю ширину (100vw) | ограничен контейнером (--site-shell-max) |
| Full | на всю ширину (100vw) | на всю ширину |

```css
/* Cover: 3 alignment modes */
.wp-block-cover:not(.alignfull):not(.alignwide) {
	max-width: var(--entry-default-max, 720px);
	margin-left: auto;
	margin-right: auto;
}
.wp-block-cover.alignwide {
	width: 100vw;
	max-width: 100vw;
	margin-left: calc(-100vw / 2 + 100% / 2);
	margin-right: calc(-100vw / 2 + 100% / 2);
}
.wp-block-cover.alignwide .wp-block-cover__inner-container {
	max-width: var(--site-shell-max);
	margin: 0 auto;
	padding: 0 var(--site-shell-pad);
}
.wp-block-cover.alignfull {
	width: 100vw;
	max-width: 100vw;
	margin-left: calc(-100vw / 2 + 100% / 2);
	margin-right: calc(-100vw / 2 + 100% / 2);
}
```

Добавить в `css/content.css` темы (или любой CSS-файл, загружаемый на всех страницах).

### Проверка

```bash
# 1. Есть ли add_theme_support
curl -s 'http://site/wp-content/themes/gbm-template/css/content.css' | grep -c 'alignfull'

# 2. Работает ли на фронтенде — скриншот
browser_navigate('http://site/page-with-full-cover/')
browser_vision(question='Cover-блок на всю ширину?')
```

## Питфоллы

- `add_theme_support('align-wide')` включает поддержку в редакторе, но **не добавляет CSS**. Нужен второй шаг.
- `.alignfull` работает только если родительский контейнер (`.site-shell`, `.entry-content`) не имеет `overflow: hidden`.
- Если используется шаблон страницы "Посадочная страница" (`page-landing.php`), нужно убедиться что он не оборачивает `the_content()` в дополнительный контейнер с max-width.
- Для страниц (не постов) `.post-template-default .entry-content` не применяется — max-width на `.entry-content` не установлен, что проще для full-width.
