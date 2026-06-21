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

Standard deploy command:
```bash
sshpass -p '<pass>' ssh root@<host> "cat > /var/www/<dir>/index.html" < local.html
```

Always validate JS with `node -c` before deploy. Always back up the server file first (`cp index.html index.html.backup`).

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
  ru: { hero_title: 'Заголовок' },
  zh: { hero_title: '标题' }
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

if (lang !== 'ru') applyLang(lang);
```

### ⚠️ PITFALL: DO NOT put data-i18n on the toggle button

If the toggle button has `data-i18n="lang_btn"`, then `applyLang()` modifies the button's `innerHTML` while it's still processing the click event. On mobile browsers (Chrome Android, Xiaomi), this causes the language to flash and immediately revert — `toggleLang()` fires twice.

**Fix:** Remove `data-i18n` from the button. Give it an `id`. Update `btn.textContent` manually inside `applyLang()`.

### Key mismatch in dynamic content

If dynamic modals build translation keys programmatically, ensure construction matches i18n object:

```javascript
// BAD: key 'cave_grafsky_text' but i18n has 'cave_graf_text'
var key = 'cave_' + id + '_text';

// GOOD: apply same replacements
var key = 'cave_' + id.replace('grafsky','graf').replace('tupichki','tup') + '_text';
```

## Map with Leaflet

Use numbered circular markers (`L.divIcon`) — more readable than default pins. Color-code by category. For driving routes: hardcode OSRM coordinates in JS for instant rendering.

## Pre-release QA

Before publishing, run a browser-console test suite checking: page load, language toggle (both directions, no flash), all modals (RU+ZH), gallery images, share/CTA links, phone buttons, nav links, weather translations, zero JS errors. Reference: `references/browser-test-suite.js`

## Common pitfalls

- **Missing data-i18n**: Audit every text node — weather cards, labels, section titles. If it should translate, it needs `data-i18n`.
- **innerHTML on live elements**: Use `textContent` for timer digits, button labels, plain text. `innerHTML` replaces child DOM and causes issues on elements being processed.
- **Template literals in onclick**: Subagents break JS template literals in `onclick`. Use string concatenation: `'<div onclick="fn(' + i + ')">'`.
