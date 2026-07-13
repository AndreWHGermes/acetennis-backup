# Cover Block Alignment — Three Modes

## The CSS (enqueue in style.css)

```css
/* Prerequisite: constrain entry-content on landing pages */
.landing-page .entry-content {
    max-width: var(--site-shell-max);
    margin: 0 auto;
    padding: 0 var(--site-shell-pad);
}

/* Mode 2: Wide — bg full-width, content in container */
.wp-block-cover.alignwide {
    width: 100vw;
    max-width: 1920px;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
    overflow: visible;              /* required — WP core sets overflow:clip */
}
.wp-block-cover.alignwide .wp-block-cover__inner-container {
    max-width: var(--site-shell-max);
    margin: 0 auto;
    padding: 0 var(--site-shell-pad);
}

/* Mode 3: Full — everything full-width (capped at 1920px) */
.wp-block-cover.alignfull {
    width: 100vw;
    max-width: 1920px;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
    overflow: visible;              /* required — WP core sets overflow:clip */
}
.wp-block-cover.alignfull .wp-block-cover__inner-container {
    max-width: none;
    padding: 0;
}
```

## Key rules

| Mode | Block (bg) | Inner content | CSS |
|------|------------|---------------|-----|
| **None** | inside `.entry-content` | inside `.entry-content` | **NO custom CSS** — natural flow |
| **Wide** | 100vw (capped 1920px) | constrained to `--site-shell-max` (1180px) | `overflow: visible`, negative margins, inner-container constrained |
| **Full** | 100vw (capped 1920px) | 100vw | `overflow: visible`, negative margins, inner-container `max-width: none` |

## Prerequisites

1. `add_theme_support('align-wide')` in `functions.php`
2. `.entry-content` must have a defined `max-width` (otherwise all modes appear full-width)
3. CSS variables `--site-shell-max`, `--site-shell-pad`, defined in `:root`
4. No `overflow: hidden` on ancestors — prevents negative-margin breakout
5. The CSS file must be ENQUEUED via `wp_enqueue_style()`, not just @import

## Потенциальные проблемы

### Фон обрывается (background clipping)
WP core: `.wp-block-cover { overflow: clip; }`. Решение: `overflow: visible` на `.alignwide`/`.alignfull`.

### Браузерный кэш
`style.css?ver=1.0.0` кэшируется. Файл на сервере может быть новым, но браузер грузит старый.
- **Диагностика:** `fetch('/style.css?bust=N').then(r=>r.text()).then(t=>t.includes('alignwide'))`
- **Решение:** `Ctrl+Shift+R` (hard refresh) или сменить `_S_VERSION` в `functions.php`

### @import ≠ enqueue
Редактирование `css/content.css` через админку бесполезно, если он загружен через `@import` в `style.css`. WP темы грузят CSS через `wp_enqueue_style()`.
- **Диагностика:** `document.querySelectorAll('link[rel=stylesheet]')` — проверить, какой файл реально загружен
- **Решение:** править `style.css` (всегда enqueued) или другой файл из списка enqueued
