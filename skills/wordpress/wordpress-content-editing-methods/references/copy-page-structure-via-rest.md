# Copy Page Structure From One Page to Another via REST API

## When to use

You have a reference page with a working bento grid (Cover → Grid → Card structure) and want to replicate it on another page — with different text and CSS classes.

## 🚨 CRITICAL: use `content.raw` with `context=edit`, NOT `content.rendered`

`content.rendered` returns **rendered HTML** (no Gutenberg block comments). If you PUT that back, WordPress saves it as a **Classic Block** — not editable as separate blocks.

`content.raw` (available with `context=edit`) returns **serialized Gutenberg comments** (`<!-- wp:cover -->` etc.) — the only format that preserves proper editable blocks.

| Approach | Gutenberg comments? | Result in editor |
|----------|-------------------|------------------|
| `content.rendered` (default) | ❌ No | Classic Block (one big HTML block) |
| `content.raw` (with `context=edit`) | ✅ Yes | Separate, editable blocks |

## Prerequisites

- Browser session logged into WordPress admin
- Know the source page ID and target page ID
- Get the REST API nonce from browser console: `window.wpApiSettings.nonce`

## Workflow

### Step 1 — Get reference page raw content (WITH Gutenberg comments)

```javascript
var xhr = new XMLHttpRequest();
xhr.open('GET', '/wp-json/wp/v2/pages/119?context=edit&_fields=content', false);
xhr.setRequestHeader('X-WP-Nonce', '8503055e48');
xhr.send();
var templateRaw = JSON.parse(xhr.responseText).content.raw;
```

Use synchronous XHR (not fetch) so the result is immediately available.

The `context=edit` query parameter gives access to `content.raw` which contains the full Gutenberg comment markup (`<!-- wp:cover {...} -->`, `<!-- wp:gbm-template/card {...} -->`, etc.).

### Step 2 — Extract the section you need

The reference page typically has multiple sections (cover blocks). Extract just the first:

```javascript
// Find the last </div></div> that closes the cover — search for the trailing
// area after the last known block (landing-grid-scroll / gbm-slider-mob)
var coverStart = templateRaw.indexOf('<!-- wp:cover');
var sectionEnd = coverStart + 50;
// Navigate to find the cover's closing comment
var coverClosePos = templateRaw.indexOf('<!-- /wp:cover -->', coverStart);
var firstSection = templateRaw.substring(coverStart, coverClosePos + '<!-- /wp:cover -->'.length);
```

### Step 3 — Modify text and classes (work on Gutenberg comments, not just HTML)

Since the content has Gutenberg comments, replace both the comment attributes AND the inner HTML:

```javascript
// Replace heading text (appears in both Gutenberg comment and HTML)
var modified = firstSection
  .replace('Bento Grid', 'Секция 1 — без bento-grid-mobile')
  .replace('Ассиметричная сетка — главный тренд 2025-2026.',
           'На мобильном — схлопывается в 1 колонку')
  // Add classes to grid: modify the "className" in wp:group JSON attributes
  .replace(
    '<!-- wp:group {"className":"gbm-slider-mob"',
    '<!-- wp:group {"className":"gbm-slider-mob bento-grid-mobile scroll-row"'
  );
```

**Important:** When adding CSS classes to a Group block, modify the `className` attribute in the `<!-- wp:group -->` JSON, not just the `<div class="...">` HTML. Gutenberg reads the class from the JSON.

### Step 4 — Combine sections and PUT to target page

```javascript
var section1 = modified; // first section — without bento-grid-mobile
var section2 = firstSection  // duplicate for second section
  .replace('Bento Grid', 'Секция 2 — с bento-grid-mobile')
  .replace('Ассиметричная сетка — главный тренд 2025-2026.',
           'Сохраняет сетку на мобильном + скролл-слайдер')
  .replace(
    '<!-- wp:group {"className":"gbm-slider-mob"',
    '<!-- wp:group {"className":"gbm-slider-mob bento-grid-mobile scroll-row"'
  );

var newContent = section1 + '\n\n\n\n' + section2;

var putXhr = new XMLHttpRequest();
putXhr.open('PUT', '/wp-json/wp/v2/pages/178?context=edit', false);
putXhr.setRequestHeader('X-WP-Nonce', '8503055e48');
putXhr.setRequestHeader('Content-Type', 'application/json');
putXhr.send(JSON.stringify({
  content: newContent,
  title: 'Bento Grid — демо классов'
}));
var result = JSON.parse(putXhr.responseText);
// result.id, result.status, result.slug
```

**Note:** Add `?context=edit` to the PUT URL too — it ensures the server returns the full response with `content.raw`.

## Pitfalls

### ⚠️ Classic Block trap — DO NOT use `content.rendered`

If you GET `content.rendered` and PUT it back as `content`, WordPress has no Gutenberg comment markers — it saves as a single Classic Block (`<!-- wp:block -->` with HTML). The editor will show "Classic" block instead of separate Cover/Group/Card blocks.

**Fix:** Always use `?context=edit&_fields=content` and `content.raw`.

### ⚠️ Nonce expires

The browser session nonce (`window.wpApiSettings.nonce`) has a limited lifetime (~24h, resets on login). If PUT returns `rest_cookie_invalid_nonce`, refresh the admin page and get a fresh nonce.

### ⚠️ Modifying Gutenberg JSON — careful with `replace()`

The `className` attribute in `<!-- wp:group {"className":"gbm-slider-mob"} -->` is JSON. When using `replace()`, match the exact JSON string. Whitespace and property order must match. If the Gutenberg comment spans multiple lines, use a multi-line regex or `indexOf` + substring.

### ⚠️ Synchronous XHR is deprecated but works

Modern browsers warn about synchronous `XMLHttpRequest` on the main thread. For agent use (not user-facing), this is fine. Alternatives:
- Use `fetch` with `async/await` wrapped in a function
- Use `return` value at the end of the console expression

### ⚠️ CMS Gutenberg may add `<p></p>` wrappers

When updating content via REST (not via the editor's `wp.data` API), WordPress may auto-add empty `<p></p>` paragraphs inside card inner containers. These don't break the frontend but may add minor whitespace.
