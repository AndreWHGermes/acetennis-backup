---
name: landing-page-builder
description: Build compact, mobile-first informational landing pages (event pages, trip planners, mini-sites). Interactive maps, clickable modals, photo galleries, compact card layouts. Use when user asks for a temporary site, event page, trip planner, or information landing.
---

# Landing Page Builder

Rapidly build compact, mobile-first informational landing pages. Suitable for event pages, trip planners, temporary sites, group coordination pages.

## When to use

- User asks for a temporary informational website
- Event page / trip planner / group coordination site
- "Make a simple site for..." with maps, schedule, participants
- Single-page site that works on mobile, no backend needed

## Design principles (from user feedback)

- **Compact is better than long.** Avoid vertical stretching. Use click-to-expand (modals) instead of showing everything inline.
- **No duplicate blocks.** Each piece of information should appear once.
- **Mobile-first.** Buttons large enough to tap, cards stack on narrow screens.
- **Clickable cards.** Short preview text + "Read more →" button that opens a modal with full content.
- **Interactive map preferred.** Leaflet + OpenStreetMap, not embedded Yandex iframe.
- **Horizontal scroll galleries.** Photos in a scrollable strip, not a grid. Swipe-friendly on mobile.

## Stack

- Single HTML file, no build step
- Leaflet.js for maps (CDN: `unpkg.com/leaflet@1.9.4`)
- Pure CSS: Manrope + Space Grotesk fonts
- Vanilla JS for modals and interactivity

## Coordinate sourcing — CRITICAL

**Never use Yandex Maps `?ll=` parameter as object coordinates.** That's the map center, not the object location.

For Leaflet/OSM maps, get coordinates from OSM data:
1. Use **Overpass API** to query OSM for named nodes/ways:
   ```
   POST https://overpass-api.de/api/interpreter
   data=[out:json];(node["name"~"Жемчужная"](lat_min,lon_min,lat_max,lon_max););out center;
   ```
2. These coordinates match the label positions rendered on OSM tiles — markers will be exactly where labels appear.
3. See `references/osm-coordinates.md` for full workflow.

## Component patterns

### Clickable cards → modals
```html
<!-- Card -->
<div class="info-card" onclick="openModal('key')">
  <h3>Title</h3>
  <p>Short preview text...</p>
  <p class="read-more">Read more →</p>
</div>
```

```javascript
// Modal with expandable image
function openModal(id) {
  var data = contentData[id];
  var html = '<h3>'+data.title+'</h3>'+data.text;
  if(data.img) html += '<img src="'+data.img+'" onclick="event.stopPropagation();openFullImage(\''+data.img+'\')">';
  modalBody.innerHTML = html;
  modalOverlay.classList.add('open');
}
```

### Numbered map markers
```javascript
var icon = L.divIcon({
  className: 'num-marker',
  html: '<div style="background:'+color+';color:#fff;border-radius:50%;width:26px;height:26px;...">'+num+'</div>',
  iconSize: [32,32], iconAnchor: [16,16], popupAnchor: [0,-16]
});
L.marker([lat, lon], {icon: icon}).addTo(map).bindPopup(name);
```

### Horizontal scroll gallery
```css
.img-strip { display:flex; gap:12px; overflow-x:auto; scroll-snap-type:x mandatory; }
.img-strip img { width:280px; flex-shrink:0; scroll-snap-align:start; }
```

## Image sourcing

1. **Pollinations.ai** for generated images:
   ```
   https://image.pollinations.ai/prompt/DESCRIPTION?width=800&height=600&nologo=true
   ```

2. **Wikimedia Commons** for real photos. Use the API to search and get direct URLs:
   - Search: `api.php?action=query&list=search&srsearch=QUERY&srnamespace=6`
   - Get URL: `api.php?action=query&titles=FILE_TITLE&prop=imageinfo&iiprop=url`
   - URL-encode Cyrillic titles properly (use Python's `urllib.parse.quote`)

3. See `references/image-sourcing.md` for detailed workflow.

## Pitfalls

- **Yandex `?ll=` is NOT object coordinates.** It's the viewport center. Always use OSM/Overpass data for marker placement.
- **Do not stretch vertically.** User feedback: "ты сильно растянул по вертикали." Use modals, collapsible sections, compact cards.
- **No duplicate blocks.** Every piece of info should appear exactly once.
- **Images in modals must be clickable** to enlarge to full screen. Add `onclick="event.stopPropagation();openFullImage(src)"` on modal images.
- **Test on mobile.** User views these on phone. Nav must not overflow, buttons must be tappable.
- **Wikimedia Commons Cyrillic titles** need proper URL encoding. Use Python's `urllib.parse.quote` or `requests.utils.quote`.
