---
name: wordpress-ops
description: "Safely edit WordPress content, deploy CSS/JS, manage Gutenberg blocks, and avoid common pitfalls (full-post overwrite, docker cp permission breaks, Swiper CSS conflicts)."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
---

# WordPress Ops — Content Editing, Deployment & Block Management

## Trigger

Use this skill when editing WordPress page/post content, deploying CSS/JS changes to a WordPress site, or troubleshooting Gutenberg block rendering issues.

## 🚨 Rule 1: Never Replace — Always Patch

**The critical lesson from a production incident (June 2026):** Using `wp post update --post_content="..."` replaces the ENTIRE page content. If you only want to change one section (e.g., fix the Hero block), you WILL wipe out all other sections.

### Correct workflow for editing page content:

**Option A — Revisions (safe):**
```bash
# 1. Save current content as backup
wp post get <ID> --field=post_content > backup-$(date +%s).html

# 2. Find the latest revision before your changes
wp post list --post_type=revision --post_parent=<ID> --format=table --fields=ID,post_date

# 3. Restore from revision if you broke something
wp post update <ID> --post_content="$(cat revision-file.html)"
```

**Option B — Targeted insert (when adding sections):**
```bash
# 1. Get current content
wp post get <ID> --field=post_content > current.html

# 2. Use Python to do a string-based insert between sections
# Find markers (heading text, block comments) and insert new content

# 3. Use the merged file
wp post update <ID> --post_content="$(cat merged.html)"
```

**Option C — REST API (for single-field updates):**
```bash
# Create application password first:
wp user application-password create admin <name> --porcelain

# Then PATCH via REST:
curl -X POST http://localhost/wp-json/wp/v2/pages/<ID> \
  -H "Content-Type: application/json" \
  -H "Authorization: Basic $(echo -n 'admin:PASSWORD' | base64)" \
  -d '{"content": "new content"}'
```

### Finding markers for insertion

When inserting sections between existing ones, find unique text markers:
```python
# In Python, use string search with the content from `wp post get`
old_marker = 'unique section heading text'
next_marker = 'next section heading text'
old_start = current.find(old_marker)
next_start = current.find(next_marker)
# Insert between them
```

⚠️ **WordPress stores HTML with Gutenberg comment blocks, not just visible text.** Search for the text INSIDE HTML tags (e.g., `2. Карточка stack — картинка сверху, текст снизу (bm-card-stack)`), not just the bare text. Unicode characters (em dashes —, quotes, etc.) may not match plain ASCII — use `grep` to find the exact string first.

### Revisions storage

WordPress keeps automatic revisions. **WordPress auto-deletes old revisions once they exceed ~5 per post** (configurable via `WP_POST_REVISIONS` in wp-config.php). If you update a post 6+ times, the oldest revision with original content is silently deleted.

```bash
# List revisions
wp post list --post_type=revision --post_parent=<POST_ID> --format=table --fields=ID,post_date

# Get the oldest available revision
REV_ID=$(wp db query "SELECT ID FROM wp_posts WHERE post_type='revision' AND post_parent=<ID> ORDER BY ID ASC LIMIT 1")
wp post get $REV_ID --field=post_content > oldest.html
```

**Consequence:** multiple rapid `wp post update` calls (e.g., testing cover block creation) can permanently lose original content. **Always backup BEFORE any content edits:**
```bash
wp post get <ID> --field=post_content > backup-$(date +%s).html
```

The oldest revision often has the original full content (before any edits). But once it's auto-purged, the only recovery option is a database restore from a SQL dump.

## 🚨 Rule 2: Fix File Permissions After `docker cp`

**`docker cp` sets files as `root:root` with `-rw-------` (600) permissions.** Apache/nginx in the container cannot serve these files, returning 403 Forbidden. This breaks ALL CSS/JS for the site.

**Bug symptom:** CSS/JS files return 403 when loaded via the browser, but the file exists on disk with correct content.

**Fix immediately after every docker cp:**
```bash
docker exec <container> chown www-data:www-data /path/to/file
docker exec <container> chmod 644 /path/to/file
# Or fix recursively:
docker exec <container> find /var/www/html/wp-content/plugins/<plugin>/assets/ -type f -exec chown www-data:www-data {} \; -exec chmod 644 {} \;
```

**Cache busting after permission fix:**
```bash
docker exec <container> touch /path/to/file.css  # changes mtime → WordPress updates ver param
```

**Note:** This applies to ALL asset files (CSS, JS, images) that were copied into the container via `docker cp`. Always check permission after deployment.

## Swiper Slider CSS Pitfalls (Gutenberg + GBM)

When building Gutenberg sliders with Swiper.js in a WordPress theme/plugin context, these CSS rules must be present:

### 1. `overflow: hidden` is MANDATORY

Swiper requires `overflow: hidden` on the `.swiper` container. `overflow: visible` causes ALL slides to be visible at once — "скроллятся все сразу, одним слайдом".

```css
.gbm-slider.swiper {
    overflow: hidden !important;  /* NOT visible! */
}
```

### 2. Wrapper must have `display: flex`

The `.swiper-wrapper` needs explicit `display: flex !important` because theme CSS may override it back to `block`:
```css
.gbm-slider.swiper .swiper-wrapper {
    display: flex !important;
    width: 100% !important;
}
```

### 3. Slides need `flex-shrink: 0`

```css
.gbm-slider.swiper .swiper-slide {
    flex-shrink: 0 !important;
    height: auto !important;
}
```

### 4. `slidesOffsetBefore/After` conflicts with `slidesPerView: auto`

Using `slidesOffsetBefore: 24` in Swiper config with `slidesPerView: 'auto'` can cause layout issues where the slide positions don't account for the offset correctly. **Prefer CSS padding on first/last slides instead:**

```css
@media (max-width: 781px) {
    .gbm-slider.swiper .swiper-slide:first-child {
        padding-left: 24px !important;
    }
    .gbm-slider.swiper .swiper-slide:last-child {
        padding-right: 24px !important;
    }
}
```

### 5. Don't use padding on `.swiper-wrapper`

Adding `padding-left`/`padding-right` to the `.swiper-wrapper` confuses Swiper's width calculations and breaks slide positioning. Use per-slide padding instead.

### 6. Full-width on mobile

To make a slider inside a Cover block stretch full-width on mobile while keeping the Cover's padding:
```css
@media (max-width: 781px) {
    .gbm-slider.swiper {
        width: 100vw !important;
        margin-left: calc(-50vw + 50%) !important;
        margin-right: calc(-50vw + 50%) !important;
        max-width: none !important;
        border-radius: 0 !important;
        overflow: hidden !important;
    }
}
```

### 7. Mobile breakpoint consistency

Ensure the CSS mobile breakpoint (max-width in px) matches the JS breakpoint used in Swiper config:
```js
var MOBILE_BREAKPOINT = 781;  // WordPress tablet breakpoint
```

### 8. Gutenberg comment blocks

All Gutenberg blocks must be wrapped in proper comment tags:
```html
<!-- wp:cover {"align":"full",...} -->
<div class="wp-block-cover alignfull">...</div>
<!-- /wp:cover -->
```

Missing the opening or closing comment tag causes the block to not render properly. The JSON attributes in the opening comment MUST match the actual HTML classes/styles.

## Full-width Slider Base Template (GBM-style)

Template for a working Swiper slider in a Gutenberg page using the gbm-slider pattern:

```html
<!-- wp:group {"className":"gbm-slider","layout":{"type":"flex"}} -->
<div class="wp-block-group gbm-slider"><div class="wp-block-group__inner-container">
<!-- wp:cover {"style":{...}} -->
<div class="wp-block-cover" style="min-height:280px"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-40 has-background-dim"></span><div class="wp-block-cover__inner-container">
<h3 class="wp-block-heading">Slide 1</h3>
</div></div>
<!-- /wp:cover -->
<!-- wp:cover {"style":{...}} -->
<div class="wp-block-cover" style="min-height:280px"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-40 has-background-dim"></span><div class="wp-block-cover__inner-container">
<h3 class="wp-block-heading">Slide 2</h3>
</div></div>
<!-- /wp:cover -->
</div></div>
<!-- /wp:group -->
```

The JS plugin (`frontend.js`) converts `.gbm-slider` → Swiper by:
1. Finding child blocks inside `.wp-block-group__inner-container`
2. Moving them into a dynamically created `.swiper-wrapper`
3. Adding `.swiper-slide` class to each child
4. Initializing `new Swiper(el, config)`

## 🚨 Rule 3: Cover Block Height Traps

Gutenberg Cover blocks with `min-height` in vh units create empty space proportional to the viewport. On large screens, `min-height: 50vh` = ~360-540px of forced height, regardless of content volume.

**When to use min-height:**
- Large images as background: 70-80vh (proper hero)
- Content-heavy sections with columns/stats: auto (let content define height)
- Simple CTA with heading + button: auto or max 40vh

**Best practice when creating Cover blocks:**
- For hero with image → use min-height (60-80vh)
- For stat/chart sections → NO min-height, padding: 4rem
- For CTA sections → NO min-height, padding: 4rem
- **Cover blocks with min-height:** don't add large `min-height` to blocks with minimal content. CSS-only override: `.wp-block-cover { min-height: auto !important; }` if you can't edit page content.

## 🚨 Rule 4: GBM Block Modes & "Восстановить контент" Error

**Critical insight (learned 26.06.2026):** Gutenberg Block Modes (GBM, `gblocks-block-modes` plugin) are NOT separate block types. They're CSS classes on STANDARD Gutenberg blocks (Cover, media-text, columns, group) added via `registerBlockStyle()`.

### Editor UI vs raw content — the common trap

| Что видит пользователь в редакторе | Что реально в `wp post get --field=post_content` |
|---|---|
| `gblocks/hero` как отдельный блок | `<!-- wp:cover {"className":"bm-card-hero",...} -->` (стандартный Cover) |
| `gblocks/card-split` как блок | `<!-- wp:media-text {"className":"bm-card-split",...} -->` (стандартный media-text) |
| `gblocks/stats-grid` как блок | `<!-- wp:columns {"className":"bm-card-stats",...} -->` (стандартные Columns) |

**Diagnostic implication:** `grep -c 'wp:gblocks/hero'` returns 0 even when the user sees 6 Hero blocks in the editor. The blocks ARE there — as standard Cover blocks with `bm-card-hero` CSS class. Search for `bm-card-*` classes instead.

### Why "восстановить контент" / "Recover Content" appears

WordPress Editor shows this warning when:

1. A block uses a **registered block style** (CSS class added via `registerBlockStyle()`)
2. The plugin that registers this style is inactive, deleted, or broken
3. The editor can't find the style definition — and panics with "неожиданное содержимое"
4. The block may render FINE on the frontend (CSS class is still in HTML, just not recognized in editor)

**For GBM blocks specifically:**
- `gblocks-block-modes.php` registers block styles for `core/cover`, `core/media-text`, `core/group`, `core/columns`
- Styles stored in `wp_gblocks_block_modes` DB table + PHP registration
- If registration is broken (plugin damaged, migration not run, file corrupted) — editor can't match the class

### How to diagnose

```bash
# 1. Find all GBM classes in the content
wp post get <ID> --field=post_content | grep -oP 'bm-[a-z-]+' | sort -u

# 2. Verify the plugin is alive (not 500, not deactivated)
curl -s -o /dev/null -w "%{http_code}" \
  'http://localhost/wp-content/plugins/gblocks-block-modes/gblocks-block-modes.php'

# 3. Compare block count DB vs Front
COUNT_DB=$(wp post get <ID> --field=post_content | grep -c 'bm-card-hero')
COUNT_FRONT=$(curl -s 'http://localhost/?p=<ID>' | grep -c 'bm-card-hero')
echo "DB: $COUNT_DB, Front: $COUNT_FRONT"
# If DB > 0, Front = 0 → broken content, restore from revision
```

### How to fix

**A — Reactivate / repair the plugin:**
```bash
docker exec wp-demo wp plugin deactivate gblocks-block-modes --allow-root
docker exec wp-demo wp plugin activate gblocks-block-modes --allow-root
```

**B — Strip GBM classes from content (if ditching the plugin):**
```bash
CONTENT=$(wp post get <ID> --field=post_content | sed 's/ bm-card-hero//g')
# Always backup first!
echo "$CONTENT" > fixed.html
wp post update <ID> --post_content="$(cat fixed.html)"
```

**C — Just ignore** (if the frontend renders fine):
- The warning is editor-only, users can click "Восстановить" or just re-save
- Sometimes the editor panics without a real cause

### Pitfall: don't search for `gblocks/hero` in raw content

If the user says "у нас 6 Hero блоков" and grep shows 0 — **that's normal.** Heroes are Cover/media-text blocks with GBM classes. Search correctly:

```bash
# Count all "Hero" blocks (Cover blocks with GBM classes)
wp post get <ID> --field=post_content | grep -oP '(bm-card-hero|bm-card-split|bm-card-stats)' | sort | uniq -c

# Count all Cover blocks (where most Heroes live)
wp post get <ID> --field=post_content | grep -c 'wp:cover'
```

## File Transfer to Docker Containers

**⚠️ Shell escaping with `$()` and `wp-cli` can corrupt Gutenberg markup.** The `>` symbol in `<!-- -->` may be interpreted as shell redirect in some contexts.

### Reliable pattern — base64 transfer:
```bash
# 1. Base64 encode the content on the host
base64 -w0 content.html > content.b64

# 2. Copy b64 file to container
docker cp content.b64 container:/tmp/

# 3. Decode inside container
docker exec container sh -c "base64 -d /tmp/content.b64 > /tmp/content.html"

# 4. Use wp-cli
docker exec container sh -c 'wp post update <ID> --allow-root --post_content="$(cat /tmp/content.html)"'
```

### Verify after every content update:
```bash
# Check that the page renders with all sections
curl -s 'http://localhost/?p=<ID>' | grep -c 'wp-block-cover'
# Compare with count in post_content
wp post get <ID> --field=post_content | grep -c 'wp-block-cover'
```

If the rendered count is 0 but the DB count > 0, the Gutenberg comment format is broken — restore from backup.

## CSS Deployment via WordPress Customizer (when plugin editor is read-only)

When `DISALLOW_FILE_EDIT` is set in `wp-config.php` or file permissions prevent direct editing via the Plugin/Theme Editor, use the **WordPress Customizer**:

**Path:** Внешний вид → Настроить → Дополнительные стили

**Когда использовать:**
- Plugin editor shows "Просмотр (неактивен)" — файл нередактируемый
- Нет доступа к Docker контейнеру для `docker cp`
- Нужно быстро протестировать CSS-правило без деплоя

**Как:**
1. `http://site/wp-admin/customize.php`
2. Войти (session может не persist при переходе между админ-страницами — браузерный инструмент не хранит cookies между разными browser_navigate)
3. Найти в боковой панели «Дополнительные стили» (Additional CSS)
4. Вставить CSS-код в текстовое поле
5. Для публикации: кнопка «Опубликовать» (Publish) появляется только при наличии несохранённых изменений. Если кнопка серая «Опубликовано» — изменения уже автосохранены. Если кнопка неактивна, попробовать закрыть кастомайзер — изменения могут быть опубликованы при закрытии.

**Плюсы и минусы:**
- ✅ Не требует файловых прав, SSH, Docker
- ✅ Живой preview (сразу видно результат в iframe)
- ❌ CSS применяется через инлайн `<style>` в `<head>`, а не через файл — ниже специфичность
- ❌ Не подходит для больших объёмов CSS (сотни строк)
- ❌ Не идёт в Git/репозиторий темы
- ❌ `!important` может потребоваться для переопределения существующих правил

**Когда НЕ использовать:**
- Нужно изменить JS (customizer только для CSS)
- Нужны долгоживущие изменения, которые должны пережить смену темы
- Объём CSS > 50-100 строк (лучше деплоить через docker cp/SFTP)

## 🚨 Rule 5: Safe Cover block wrapping — regex over serialize_blocks

**Critical lesson (27.06.2026):** `parse_blocks()` + `serialize_blocks()` can DROP inner block content if `innerHTML` and `innerContent` are not properly populated. Creating a `core/cover` block via the array API loses nested content on serialization.

**🚨 Дополнительная опасность — str_replace('-->', ''):** Никогда не используйте глобальное удаление `-->` для «очистки битых комментариев». WordPress все блоки оборачивает в `<!-- ... -->`, и удаление `-->` превращает КАЖДЫЙ блок в видимый текст `<!— wp:blockname`. Страница становится непригодной. Вместо этого удаляйте ТОЛЬКО точную строку: `str_replace('<!-- wp:separator -->', '', $content)`.

**✅ Safe approach — wrap existing block markup with Cover comments via preg_replace:**

```php
$existing_block_markup = '<!-- wp:heading --><h2>...</h2><!-- /wp:heading -->...';
$cover = '<!-- wp:cover {"overlayColor":"accent","dimRatio":20,"minHeight":300,"align":"full","tagName":"div"} -->'
    . "\n" . '<div class="wp-block-cover" style="min-height:300px">'
    . '<span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span>'
    . '<div class="wp-block-cover__inner-container">' . "\n"
    . $existing_block_markup
    . "\n</div></div>\n"
    . '<!-- /wp:cover -->' . "\n";
```

Use regex with `/s` flag for multi-line matching of existing sections.

## 🚨 Rule 6: Gutenberg layout="constrained" breaks Swiper

`layout: {"type":"constrained"}` on Group blocks adds horizontal padding (`padding: 4rem 2rem`) that conflicts with full-width slider styles. **Fix — use `layout: {"type":"flex","flexWrap":"nowrap"}` for slider groups.**

**Diagnosis:** `wp post get <ID> --field=post_content | grep 'constrained'`

## 🚨 Rule 7: Swiper breakpoints = min-width (inverted from CSS)

Breakpoints use **min-width**, not max-width:
- **Base config** → mobile (< breakpoint value)
- **breakpoints[N]** → desktop (≥ N)

```javascript
var BP = 781;
slidesPerView: 1,              // mobile: 1 slide
breakpoints[BP]: {
    slidesPerView: 3,          // desktop: 3 slides
    slidesOffsetBefore: 0,     // reset mobile offset
}
```

## 🚨 Rule 8: Browser sessions don't persist

Headless browser may lose login cookies across `browser_navigate`. Gutenberg editor often times out. **Use wp-cli for admin ops, browser only for visual check.**

## 🚨 Rule 9: SSH file transfer — base64 inline works

Reliable pattern for deploying PHP to Docker:
```bash
B64=$(cat script.php | base64 -w0)
ssh host "echo '${B64}' | base64 -d | docker exec -i container php"
```
stdin piping (`< file` after setsid SSH) fails with "Connection closed."

## 🚨 Rule 10: Технические CSS-значения — только через код файлов

**User preference (Фёдор, закреплено 27.06.2026):** Для проверки технических CSS-значений (padding, margin, отступы слайдера, slidesOffsetBefore, border-radius и т.п.) — НЕ использовать браузер/скриншоты/визуальную проверку. Только чтение исходных CSS-файлов темы или плагина через `cat`, `grep` и т.д.

**Правильный подход:**
```bash
# ✅ Смотреть padding Cover блока:
docker exec wp-demo sh -c 'grep -A5 "wp-block-cover" /var/www/html/wp-content/themes/bm-theme/assets/css/sections.css'

# ✅ Смотреть конфиг Swiper:
docker exec wp-demo sh -c 'grep -A10 "gbm-slider" /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.js'
```

**Неправильный подход:**
- ❌ Открывать страницу в браузере и смотреть computed styles через DevTools
- ❌ Делать скриншот и спрашивать "какой тут отступ?"
- ❌ Использовать `browser_vision` для определения CSS-свойств

**Когда можно визуально:**
- Проверка расположения блоков, адаптива, отзывчивости
- Проверка цветов, шрифтов, иконок
- UI/UX ревью (Critic mode)
- НО не для технических значений padding/margin/offset

- **Always backup before edits.** Save the current post content to a file before making ANY changes. Use `wp post get <ID> --field=post_content > backup-$(date +%s).html`.
- **Don't pipe large content through shell.** For content >5KB, write to a temp file and use `--post_content="$(cat /tmp/file.html)"` instead of inline strings.
- **CSS load order matters.** GBM plugin CSS loads AFTER theme CSS. If a rule isn't applied, check for theme overrides with `window.getComputedStyle()` in the browser console.
- **File permission check after ALL docker cp operations.** Even for JS files, PHP files, image uploads — docker cp changes ownership to root.
- **Unicode in marker strings.** WordPress stores em dashes (— U+2014), typographic quotes, non-breaking spaces. These may not match plain ASCII in Python string search. Use `grep` to find the exact bytes first.
