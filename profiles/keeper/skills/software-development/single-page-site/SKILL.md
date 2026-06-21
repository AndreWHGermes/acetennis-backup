---
name: single-page-site
description: Build and deploy rapid single-page informational sites — landing pages, event sites, trip info pages. Use when the user asks for a quick one-page site with map, schedule, gallery, i18n, and static deployment.
---

# Single-Page Informational Site

Rapid-build pattern for one-page event/info sites deployed to a static nginx server.

## When to use

- "Сделай временный сайт для мероприятия"
- "Нужен лендинг на один день"
- "Информационная страница для группы"
- Quick one-pager with map, schedule, gallery, contacts

## Stack

- Single HTML file (CSS + JS inline)
- Leaflet.js for maps (CDN)
- Vanilla JS (no framework)
- Static nginx serving
- Deploy via `sshpass` / `scp` to server

## Deployment pipeline

```
local edit → sshpass → /var/www/<project>/index.html → nginx reload
```

Standard deploy command:
```bash
sshpass -p '<pass>' ssh root@<host> "cat > /var/www/<dir>/index.html" < local.html
```

Always validate JS with `node -c` before deploy. Always back up the server file first.

## i18n / Language Toggle

### Recommended pattern

Use `data-i18n` attributes on ALL translatable elements. The toggle button is the ONE exception.

```html
<button id="langBtn" onclick="toggleLang()">🇨🇳 中文</button>
<h1 data-i18n="hero_title">Title</h1>
```

```javascript
var lang = localStorage.getItem('site-lang') || 'ru';
var i18n = {
  ru: { hero_title: 'Заголовок', /* ... */ },
  zh: { hero_title: '标题', /* ... */ }
};

function applyLang(l) {
  document.querySelectorAll('[data-i18n]').forEach(function(el) {
    var k = el.getAttribute('data-i18n');
    if (i18n[l] && i18n[l][k]) el.innerHTML = i18n[l][k];
  });
  lang = l;
  // CRITICAL: update button manually, not via data-i18n
  var btn = document.getElementById('langBtn');
  if (btn) btn.textContent = l === 'zh' ? '🇷🇺 Русский' : '🇨🇳 中文';
}

function toggleLang() {
  var next = lang === 'ru' ? 'zh' : 'ru';
  localStorage.setItem('site-lang', next);
  applyLang(next);
}

// Initial load
if (lang !== 'ru') applyLang(lang);
```

### ⚠️ PITFALL: DO NOT put `data-i18n` on the toggle button

If the toggle button has `data-i18n="lang_btn"`, then `applyLang()` modifies the button's `innerHTML` while it's still processing the click event. On mobile browsers (Chrome Android, Xiaomi), this causes the language to flash and immediately revert — `toggleLang()` fires twice.

**Fix:** Remove `data-i18n` from the button. Give it an `id`. Update `btn.textContent` manually inside `applyLang()` and on initial load.

### Key mismatch in dynamic content

If you have dynamic modals that build translation keys programmatically, ensure the key construction matches what's in the i18n object:

```javascript
// BAD: key 'cave_grafsky_text' but i18n has 'cave_graf_text'
var key = 'cave_' + id + '_text';

// GOOD: apply same replacements as i18n key naming
var key = 'cave_' + id.replace('grafsky','graf').replace('tupichki','tup') + '_text';
```

## Map with Leaflet

```html
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<div id="map" style="height:400px;border-radius:12px"></div>
```

Use numbered circular markers (`L.divIcon`) — more readable than default pin markers. Color-code by category (start=terracotta, caves=green, waterfall=teal).

For driving routes: hardcode OSRM coordinates in JS (no async fetch) for instant rendering.

## Pre-release QA checklist

Before publishing, run a browser-console test suite that checks:

1. Page loads, title correct
2. Initial language is Russian
3. Timer shows valid countdown format
4. Map container + Leaflet loaded
5. All cave modals open with >100 chars text (RU)
6. All history modals open with >100 chars text (RU)
7. Language toggle: switches to ZH, button label updates
8. All cave modals contain CJK characters after switch (ZH)
9. All history modals contain CJK characters after switch (ZH)
10. Language toggle back to RU — stable, no flash
11. Gallery image count matches expected
12. Share/CTA button href valid
13. Phone buttons exist with tel: links containing digits
14. Yandex/Google nav links exist
15. Nav anchor links exist
16. Zero JS console errors

Example test harness in `references/browser-test-suite.js`.

## Common pitfalls

- **Weather/day labels without `data-i18n`**: Every text node that should translate needs the attribute. Audit with `document.querySelectorAll('.weather-time')` — if any lack the attribute, they'll stay Russian.
- **Template literals in onclick**: Cloud Code / subagents break JS template literals inside `onclick` attributes. Use string concatenation instead: `'<div onclick="fn(' + i + ')">'` not `` `<div onclick="fn(${i})">` ``.
- **innerHTML vs textContent**: Use `textContent` for timer digits, button labels, and any plain-text-only nodes. `innerHTML` replaces child DOM and causes issues on live elements.
