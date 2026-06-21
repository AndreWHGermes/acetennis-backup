# Rapid Event Landing Page — Compact Interactive Pattern

For temporary informational sites (group trips, one-off events, weekend plans).
Mobile-first, minimal vertical scroll, click-to-reveal details.

## Core Pattern

- **Hero** — badge (date), title, 1-line description, 2 CTA buttons
- **Map** — Leaflet + OSM with numbered markers + legend (see `leaflet-osm-map.md`)
- **Clickable cards** — buttons that open modals with details, not inline text
- **Schedule** — 2-column grid of info cards, not a long vertical timeline
- **History/Trivia** — 2-column compact cards
- **Photo gallery** — 4-column clickable thumbnails → fullscreen modal
- **What to bring** — 3-column grid of small cards
- **People** — auto-fill grid + total box

## Section Spacing

Keep vertical padding tight: `section { padding:60px 0; }` (not 80-100px).
Use `gap:14px` between cards, not 24-30px. Mobile: `padding:40px 0`.

## Modal Pattern

```html
<div class="modal-overlay" id="modalOverlay" onclick="if(event.target===this)closeModal()">
  <div class="modal" id="modalContent">
    <button class="modal-close" onclick="closeModal()">×</button>
    <div id="modalBody"></div>
  </div>
</div>
```

```css
.modal-overlay { display:none; position:fixed; inset:0;
  background:rgba(0,0,0,.5); z-index:2000;
  align-items:center; justify-content:center; padding:20px; }
.modal-overlay.open { display:flex; }
.modal { background:#fff; border-radius:24px; padding:32px;
  max-width:600px; width:100%; max-height:85vh; overflow-y:auto;
  box-shadow:0 20px 60px rgba(0,0,0,.2); position:relative; }
```

Click overlay background or press Esc to close.

## Clickable Cave/Item Cards

```html
<button class="cave-btn" onclick="openCave('zhemchuzhnaya')">
  <span class="emoji">💎</span><span class="name">Жемчужная</span>
</button>
```

```javascript
var caves = {
  zhemchuzhnaya: {
    title: '💎 Пещера Жемчужная',
    text: '<p>Legend and history...</p>',
    img: 'cave-map.jpg'
  }
};

function openCave(id){
  var c = caves[id];
  var html = '<h3>'+c.title+'</h3>'+c.text;
  if(c.img) html += '<img src="'+c.img+'" style="width:100%;border-radius:16px">';
  document.getElementById('modalBody').innerHTML = html;
  document.getElementById('modalOverlay').classList.add('open');
}
```

## Schedule as Info Cards (NOT Timeline)

Replace long vertical timelines with a 2-column grid:

```css
.cols { display:grid; grid-template-columns:1fr 1fr; gap:24px; }
@media(max-width:768px) { .cols { grid-template-columns:1fr; } }
```

```html
<div class="cols">
  <div class="info-card"><h3>🚗 Выезд</h3><p>11:00 — созвон...</p></div>
  <div class="info-card"><h3>🕳️ Пещеры</h3><p>13:00 — спускаемся...</p></div>
</div>
```

## Photo Gallery with Click-to-Zoom

```html
<div class="img-strip">
  <img src="photo1.jpg" onclick="openImage(this.src,'Caption')">
  <img src="photo2.jpg" onclick="openImage(this.src,'Caption')">
</div>
```

```css
.img-strip { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }
.img-strip img { width:100%; aspect-ratio:4/3; object-fit:cover;
  border-radius:16px; cursor:pointer; transition:transform .3s; }
.img-strip img:hover { transform:scale(1.03); }
@media(max-width:768px) { .img-strip { grid-template-columns:1fr 1fr; } }
```

## Anti-patterns to Avoid

- ❌ Long vertical timelines with 8+ items — use compact 2-col cards
- ❌ Repeating the same information block twice
- ❌ Duplicate section titles with slightly different content
- ❌ Yandex iframe with wrong coordinates from `?ll=` org pages
- ❌ Fake/placeholder "team photos" — use real location photos from Commons
- ❌ Static images without click-to-enlarge
- ❌ Spreading trivia/history across 4+ tall blocks — consolidate into 2-col grid
