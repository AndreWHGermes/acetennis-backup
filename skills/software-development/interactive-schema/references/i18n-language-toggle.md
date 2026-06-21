# i18n Language Toggle Pattern

Single-page site pattern for toggling between two languages without page reload.

## Structure

### 1. HTML: `data-i18n` attributes on every translatable element

```html
<h1 data-i18n="hero_title">Hello World</h1>
<p data-i18n="hero_desc">This is a description.</p>
<button id="langBtn" onclick="toggleLang()">🇨🇳 中文</button>
```

⚠️ **Toggle button MUST NOT have `data-i18n`.** See Pitfall #1 below.

### 2. JS: Translation object + apply function

```javascript
var lang = localStorage.getItem('site-lang') || 'ru';
var i18n = {
  ru: { hero_title: 'Привет мир', hero_desc: 'Описание.' },
  zh: { hero_title: '你好世界', hero_desc: '描述。' }
};

function applyLang(l) {
  document.querySelectorAll('[data-i18n]').forEach(function(el) {
    var k = el.getAttribute('data-i18n');
    if (i18n[l] && i18n[l][k]) el.innerHTML = i18n[l][k];
  });
  lang = l;
  // Update toggle button MANUALLY (not via data-i18n — see Pitfall #1)
  var btn = document.getElementById('langBtn');
  if (btn) btn.textContent = l === 'zh' ? '🇷🇺 Русский' : '🇨🇳 中文';
}

function toggleLang() {
  var next = lang === 'ru' ? 'zh' : 'ru';
  localStorage.setItem('site-lang', next);
  applyLang(next);
}

// Apply saved language on load
if (lang !== 'ru') applyLang(lang);
else {
  // Ensure button text is correct on fresh load
  var btn = document.getElementById('langBtn');
  if (btn) btn.textContent = '🇨🇳 中文';
}
```

### 3. Language persists across sessions via `localStorage`

## Pitfalls

### 1. 🔴 CRITICAL: Toggle button MUST NOT have `data-i18n`

**The bug:** When the toggle button has `data-i18n="lang_btn"`, the `applyLang()` function replaces its `innerHTML` during the click event. On mobile Chrome (Android), modifying the DOM of the clicked element while its event is being processed triggers a **second click event**, causing a double-toggle: language switches to Chinese and immediately back to Russian.

**The fix:** 
- Give the button an `id` (e.g., `id="langBtn"`)
- Remove `data-i18n` from the button entirely
- Update button text manually via `textContent` inside `applyLang()` — AFTER the `[data-i18n]` loop, not during it
- Sync button text on initial page load

**Why this works:** `textContent` replaces only the text node, not the entire innerHTML. It does not trigger DOM mutation side-effects that mobile browsers interpret as a re-trigger.

### 2. HTML in translations
If translation values contain HTML (like `<strong>`), use `innerHTML` not `textContent` — but only for content elements, never for the toggle button.

### 3. Dynamic content
Cave names in buttons, schedule texts — every piece of visible text needs a `data-i18n` key.

### 4. One toggle button only
If you put the toggle in both nav and hero, remove the duplicate. One is enough.

### 5. Default fallback
Always keep the Russian (default) text in the HTML as fallback content between the tags.

### 6. Testing
After adding translations, click the toggle and scan every section. Missing `data-i18n` attributes will silently show the original language. On mobile, test at least 3 toggles in a row to catch double-fire bugs.

### 7. Dynamic key construction must match i18n keys
When building translation keys programmatically (e.g., `openCave(id)` constructs `'cave_'+id+'_text'`), ensure the key generation function and the i18n object use the SAME naming convention. If the i18n object has `cave_graf_text` but the key builder produces `cave_grafsky_text`, the lookup silently falls through to the Russian default. **Fix:** add `.replace('grafsky','graf')` mappings to the key builder, or rename keys to match. Same applies to `openHistory()` — add `titleKey` lookup (`'hist_'+id+'_title'`) so modal titles translate too, not just body text.
