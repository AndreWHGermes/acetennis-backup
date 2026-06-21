---
name: temporary-info-site
description: Build and deploy a single-page informational microsite for events, trips, or group activities. Mobile-first, interactive map with numbered markers, clickable cards with modal detail views, compact layout. Temporary — works for a weekend, no SEO needed.
---

# Temporary Info Site

Quickly build and deploy a single-page HTML informational site for an event, trip, or group activity. No frameworks, no build step — one HTML file served via Caddy.

## When to use

- Group trip/outing with map, schedule, participants
- Event info page for a weekend
- Any temporary informational microsite that lives for days, not months

## Architecture

- **Single HTML file** — all CSS/JS inline, one dependency (Leaflet CDN)
- **Map:** Leaflet.js + OpenStreetMap tiles (NOT Yandex iframes — no control over markers)
- **Layout:** Compact, mobile-first, sections no taller than viewport
- **Interactivity:** Clickable cards → modal dialogs with details, NOT long scroll
- **Hosting:** Any domain/subdomain via Caddy `file_server`
- **SEO:** `noindex, nofollow` — temporary site, not for search engines

## Key patterns

### 1. Map with numbered markers (Leaflet + OSM)

```html
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
var map = L.map('map').setView([lat, lon], zoom);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap', maxZoom: 18
}).addTo(map);

// Numbered markers with colored backgrounds
pts.forEach(function(p){
  var icon = L.divIcon({
    className:'num-marker',
    html:'<div style="background:'+p.c+';color:#fff;border-radius:50%;width:26px;height:26px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:12px;border:3px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.25)">'+p.n+'</div>',
    iconSize:[32,32], iconAnchor:[16,16], popupAnchor:[0,-16]
  });
  L.marker([p.lat, p.lon], {icon: icon}).addTo(map).bindPopup('<b>'+p.n+'</b>. '+p.t);
});

// Dashed route line
L.polyline(pts.map(function(p){return [p.lat,p.lon];}), {
  color:'#7c4dff', weight:2, opacity:.35, dashArray:'8,8'
}).addTo(map);
</script>
```

### 2. Clickable cards → modal detail

```html
<!-- Compact card with teaser -->
<div class="info-card" onclick="openDetail('caves')">
  <h3>Title</h3>
  <p>Short teaser text...</p>
  <p style="color:var(--secondary);font-weight:700">Читать подробнее →</p>
</div>

<!-- Modal (single instance, reused) -->
<div class="modal-overlay" id="modal" onclick="if(event.target===this)closeModal()">
  <div class="modal"><button onclick="closeModal()">×</button><div id="modalBody"></div></div>
</div>

<script>
var data = { caves: {title:'...', text:'...', img:'...'} };
function openDetail(id) {
  var d = data[id];
  var html = '<h3>'+d.title+'</h3>'+d.text;
  if(d.img) html += '<img src="'+d.img+'">';
  document.getElementById('modalBody').innerHTML = html;
  document.getElementById('modal').classList.add('open');
}
</script>
```

### 3. Design system (Neon Lab palette)

```css
:root {
  --bg: #fafafa; --surface: #ffffff;
  --primary: #ff3e6c; --secondary: #7c4dff; --accent: #00e5ff;
  --text: #1a1a2e; --subtext: #6b7280; --border: #e5e7eb;
  --radius-lg: 24px; --radius-md: 16px; --radius-sm: 12px;
  --shadow-card: 0 1px 3px rgba(0,0,0,.04);
  --gradient-btn: linear-gradient(135deg, #ff3e6c, #7c4dff);
}
```
Fonts: Manrope + Space Grotesk from Google Fonts.

## Getting coordinates RIGHT

**CRITICAL PITFALL:** Yandex Maps organization URLs use `?ll=` as the MAP CENTER, not the object's actual coordinates. Using `?ll=` values will place markers in wrong locations.

**Correct approach — Overpass API (OpenStreetMap data):**

```bash
curl -s -H "User-Agent: Hermes/1.0" \
  -X POST "https://overpass-api.de/api/interpreter" \
  --data-urlencode 'data=[out:json];(node["name"~"Place Name"](lat_min,lon_min,lat_max,lon_max););out;' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); [print(e['tags'].get('name','?'), e['lat'], e['lon']) for e in d.get('elements',[])]"
```

Overpass queries the same database that OSM tiles are rendered from — so markers will align with on-map labels.

Also works: `nominatim.openstreetmap.org` (geocoding) with proper User-Agent header.

## Photo sourcing

- **Wikimedia Commons API** — search for free-license photos:
  ```
  https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=QUERY&srnamespace=6
  ```
- Get direct URL via `prop=imageinfo&iiprop=url`
- Fallback: Yandex Images search (manual), Flickr API

## Deployment

```bash
# Copy to server
scp index.html root@HOST:/var/www/sitename/

# Caddy config
sitename.example.com {
    root * /var/www/sitename
    file_server
}

# Reload
caddy reload --config /etc/caddy/Caddyfile
```

No DNS? Use nip.io: `sitename.IP.nip.io` in Caddy config.

## Structure template

```
Hero (date + title + CTA buttons)
  ↓
Map (Leaflet + OSM, numbered markers, legend)
  ↓
Clickable cards (caves/places → modal with detail + photo)
  ↓
Schedule (2-column compact cards, not long timeline)
  ↓
History (3 clickable cards → modal articles)
  ↓
Photo gallery (img-strip grid, clickable → fullscreen)
  ↓
What to bring (grid of icon-cards)
  ↓
Participants (grid + total counter)
  ↓
CTA + Footer
```

Keep sections compact — no single section should force more than 1.5 screens of scroll on mobile. Use modals for deep content.
