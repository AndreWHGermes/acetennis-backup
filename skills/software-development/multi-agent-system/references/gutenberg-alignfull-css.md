# Gutenberg alignfull CSS — Common Pitfalls & Fixes

## The Problem

Gutenberg blocks with `align="full"` get the CSS class `.alignfull`. Standard WordPress themes use negative margins / viewport-width tricks to stretch these blocks to the viewport edge:

```css
.alignfull {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    width: 100vw;
    max-width: 100vw;
}
```

This works well when **blocks ARE intended to be full-width**. But when the user does NOT want stretching (blocks should stay inside `.entry-content`), the `alignfull` class needs to be neutered.

## Before Applying CSS Fixes — Clarify Intent

**This is the #1 lesson.** Before touching `alignfull` CSS, understand what the user expects:

- User says "blocks overflow container" → they may want blocks CONTAINED, not full-width
- User says "blocks stretch full screen" → they do NOT want full-width behavior
- User says "blocks leave gaps / too much space" → they want proper alignment within the content area

**Pattern:** When a user/coworker reports a visual layout issue with what looks like `alignfull` behavior, FIRST ask or check what they expect: "Блоки должны быть на всю ширину экрана или внутри контентной области?" Jumping to CSS fixes without clarifying the intent wastes time.

## Fix 1: Remove Full-Width Stretching (User Wants Contained Blocks)

When the user wants blocks to stay inside `.entry-content` (not stretch to viewport edge):

```css
/* Убираем растягивание alignfull на весь экран */
.alignfull {
    /* Пусто — блоки остаются внутри контейнера */
    max-width: none;
}
```

The `.alignfull` class stays on the HTML, but the block behaves like any other block within `.entry-content`. All pre-existing padding/max-width on `.entry-content` applies normally.

## Fix 2: Proper Full-Width (User DOES Want Full-Width Blocks)

When full-width IS desired, the most reliable CSS (handles scrollbar correctly):

```css
.alignfull {
    max-width: none;
    width: 100vw;
    margin-left: 50%;
    transform: translateX(-50%);
}
```

Or the traditional formula (slightly off on scrollbar pages — ~8px gap):

```css
.alignfull {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    max-width: 100vw;
    width: 100vw;
}
```

### Scrollbar Gap Issue

On desktop pages with a vertical scrollbar, `50vw` (includes scrollbar area) and `50%` (parent's content box) compute differently because the parent is centered in `viewport - scrollbar` but `50vw` is based on full viewport. Results in ~8px gap on each side.

Available fixes:
- `scrollbar-gutter: stable` on `body` — reserves scrollbar space consistently
- `overflow-y: scroll` on `html` — always shows scrollbar, width stays consistent
- Accept the ~8px — barely visible, only on desktop with scrollbar

## Fix 3: entry-content With Padding (Classic Setup)

When `.entry-content` has horizontal padding AND `alignfull` needs to work:

```css
/* Проблема: формула calc(-50vw + 50%) считает от content-box, 
   а у entry-content есть padding, уменьшающий content-box. */
.entry-content {
    padding: 2rem 1rem; /* 32px horizontal → content-box = 1168px, not 1200px */
    max-width: 1200px;
    margin: 0 auto;
}

/* Решение: убрать padding из entry-content, дать его не-full блокам */
.entry-content {
    padding: 2rem 0; /* только вертикальные отступы */
    max-width: 1200px;
    margin: 0 auto;
}

.entry-content > *:not(.alignfull):not(.alignwide) {
    padding-left: 1rem;
    padding-right: 1rem;
    max-width: 100%;
}
```

## Gallery — 2 Columns on Mobile

```css
@media (max-width: 781px) {
    .wp-block-gallery.has-nested-images {
        grid-template-columns: repeat(2, 1fr) !important;
    }
}
```

This overrides Gutenberg's default gallery layout (all images in one row on desktop, auto-columns on mobile).

## Swiper Slider Navigation Styling

When using Swiper.js sliders on a WordPress site (e.g., via GBlocks plugin):

```css
/* Navigation buttons — circle with shadow */
.swiper-button-next,
.swiper-button-prev {
    width: 40px;
    height: 40px;
    background: rgba(255,255,255,0.9);
    border-radius: 50%;
    box-shadow: 0 2px 8px rgba(0,0,0,0.12);
}

/* Arrow icons */
.swiper-button-next::after,
.swiper-button-prev::after {
    font-size: 16px;
    font-weight: 700;
    color: #333;
}

/* Pagination bullets */
.swiper-pagination-bullet {
    background: var(--wp--preset--color--accent, #0d9488);
    opacity: 0.4;
}
.swiper-pagination-bullet-active {
    opacity: 1;
}
```

## Post Content Surgery — Removing Specific Blocks

When you need to remove sections from a WordPress post programmatically (e.g., Hero blocks that broke the page):

```python
# Read current content
content = wp_post_get_content(post_id)

# Find marker boundaries
start_marker = '6 Hero-блоков'
start_idx = content[:content.find(start_marker)].rfind('<!-- wp:')

end_marker = 'Типографика'
# Find the last /wp:cover before the next section
before_end = content[:content.find(end_marker)]
end_idx = before_end.rfind('<!-- /wp:cover -->') + len('<!-- /wp:cover -->')

# Remove the section
new_content = content[:start_idx] + content[end_idx:]

# Update via wp-cli
wp_post_update(post_id, new_content)
```

## Gutenberg Block Patterns for Grid Layouts

When building pages with card grids in Gutenberg, use these block patterns. Each pattern uses core blocks (columns, group, cover, image) with GBM CSS classes for styling.

### Pattern 1: 2-Column Grid (2×2 cards)

```
columns (alignfull)
  column
    group (bm-card-stack)
      image (id=N, sizeSlug=medium_large)
      div.card-body
        heading (level=3) — title
        paragraph — text
        buttons → button (is-style-outline)
  column
    cover (bm-card-gradient, minHeight=400px, gradient)
      inner-container
        heading (level=3) — title
        paragraph — text
        buttons → button
```

Block markup:
```html
<!-- wp:columns {"align":"full"} -->
<div class="wp-block-columns alignfull"><!-- wp:column -->
<div class="wp-block-column"><!-- wp:group {"className":"bm-card-stack"} -->
<div class="wp-block-group bm-card-stack"><!-- wp:image {"id":90,"sizeSlug":"medium_large"} -->
<figure class="wp-block-image size-medium_large"><img src="..." /></figure>
<!-- /wp:image -->
<div class="card-body"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">...</h3>
<!-- /wp:heading --></div></div>
<!-- /wp:group --></div>
<!-- /wp:column --></div>
<!-- /wp:columns -->
```

### Pattern 2: 3-Column Grid

Same as above but with 3 column blocks. Each column can hold different card types.

### Pattern 3: 4-Column Grid (stats/numbers)

Used for metrics or advantage showcases. Each card is a simple bm-card-stack with centered text and a large number.

```html
<!-- wp:column -->
<div class="wp-block-column"><!-- wp:group {"className":"bm-card-stack"} -->
<div class="wp-block-group bm-card-stack"><div class="card-body" style="text-align:center">
<!-- wp:paragraph {"style":{"typography":{"fontSize":"2rem","fontWeight":"700"}},"textColor":"accent"} -->
<p class="has-accent-color has-text-color" style="font-size:2rem;font-weight:700">15+</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":4} -->
<h4 class="wp-block-heading">Лет опыта</h4>
<!-- /wp:heading --></div></div>
<!-- /wp:group --></div>
<!-- /wp:column -->
```

### Pattern 4: Uneven Columns (75/25, 66/33)

Add `width` attribute to the column block comment:

```html
<!-- wp:column {"width":"75%"} -->
<div class="wp-block-column" style="flex-basis:75%">
...
```

### Pattern 5: gbm-grid-2-mob (flex on desktop, 2-col grid on mobile)

Uses a group with GBM class instead of columns:

```html
<!-- wp:group {"className":"gbm-grid-2-mob","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-grid-2-mob">
  <!-- 4x bm-card-stack cards -->
</div>
<!-- /wp:group -->
```

### Pattern 6: bm-card-split (text left, image right)

```html
<!-- wp:group {"className":"bm-card-split"} -->
<div class="wp-block-group bm-card-split"><!-- wp:columns -->
<div class="wp-block-columns"><!-- wp:column -->
<div class="wp-block-column"><!-- heading + paragraph + buttons --></div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column"><!-- wp:image {"id":90,"sizeSlug":"large"} --></div>
<!-- /wp:column --></div>
<!-- /wp:columns --></div>
<!-- /wp:group -->
```

### Card Types Reference

| GBM Class | What it does | Visual | Best for |
|---|---|---|---|
| `.bm-card-stack` | White bg, shadow, image 220px top, hover lift | 📇 | Product cards, articles, team |
| `.bm-card-split` | Side-by-side: text left, image right (mobile: image on top) | ↔️ | Features, about sections |
| `.bm-card-gradient` | Cover + gradient bg, white text, border button | 🌈 | CTA cards, highlights |
| `.bm-card-hero` | Full image bg + dark overlay, text centered | 🖼️ | Hero sections, main banner |
| `.gbm-grid-2-mob` | Desktop: flex row. Mobile (<781px): 2-col grid | 📱 | Advantages, features on mobile |

### Gradient directions for bm-card-gradient

| Direction | CSS | Effect |
|---|---|---|
| Top-left → Bottom-right | `linear-gradient(135deg,#color1,#color2)` | Standard diagonal |
| Bottom → Top | `linear-gradient(0deg,#color1,transparent 50%)` | Dark fading up |
| Top → Bottom | `linear-gradient(180deg,#color1,#color2)` | Vertical split |
| Two-color teal→blue | `linear-gradient(135deg,#0d9488 0%,#3b82f6 100%)` | BM brand gradient |
| Dark overlay | `linear-gradient(180deg,#0f172a 0%,transparent 50%)` | Text readability on images |

## CSS File Pitfalls — Duplicate/Broken Rules

The GBlocks frontend.css can accumulate broken CSS from multiple edits. Watch for:

1. **Media queries outside their blocks** — rules that belong inside `@media (max-width: 781px)` but appear at the file root level, usually from copy-paste errors.
2. **Duplicate `.alignfull` rules** — two or more `.alignfull` rulesets in general.css or sections.css. Only the LAST one in the file applies.
3. **`calc(-50vw + 50%)` vs `margin-left: 50%; transform: translateX(-50%)`** — both achieve full-width centering but interact differently with child elements. Stick to one approach per file.

**Cleanup pattern:** If a CSS file has visible duplication, rewrite the ENTIRE file rather than patching individual rules. The patched version will be cleaner and won't have accumulated legacy cruft.

## Content Update Safety — Never Overwrite, Always Backup

**Rule derived from data loss incident (25.06.2026):** When editing WordPress post content via CLI:
1. ALWAYS save a backup before any modification: `wp post get ID --field=post_content > backup.html`
2. ALWAYS use targeted surgery (remove specific blocks) not full replacement
3. NEVER use `wp post update --post_content=` with manually written content that doesn't include ALL existing blocks — this replaces the entire post and loses blocks not in the new content
4. For safe removal: read → find boundaries → slice → write (see "Post Content Surgery" above)
5. **Revision fallback:** If a mistake happens, find the last good revision via `wp post list --post_type=revision --post_parent=ID --orderby=post_date --order=desc` and restore with `wp post update ID --post_content="$(wp post get REVISION_ID --field=post_content)"`

## Command Reference

```bash
# Get post content
docker exec wp-demo wp --allow-root post get POST_ID --field=post_content

# Update post content
docker exec wp-demo wp --allow-root post update POST_ID --post_content='<HTML>'

# List revisions
docker exec wp-demo wp --allow-root post list --post_type=revision --post_parent=POST_ID --fields=ID,post_date

# Read a specific revision
docker exec wp-demo wp --allow-root post get REVISION_ID --field=post_content
```

## CSS File Locations (BM Theme / GBlocks)

| File | Path in Container | Purpose |
|---|---|---|
| Theme general.css | `/var/www/html/wp-content/themes/bm-theme/assets/css/general.css` | Base theme: entry-content, alignments, typography |
| Theme sections.css | `/var/www/html/wp-content/themes/bm-theme/assets/css/sections.css` | Section blocks: padding, border-radius, cover blocks |
| GBlocks frontend.css | `/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css` | GBM modes: sliders, scroll, grid, gallery, cards |
| GBlocks frontend.js | `/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.js` | Swiper initialization, DOM transformation |
