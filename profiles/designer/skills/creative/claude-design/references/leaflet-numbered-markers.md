# Leaflet.js Numbered Markers Recipe

Quick-start for maps with numbered, colored markers and a legend — the pattern that replaced a broken Yandex.Maps iframe.

## Critical: Coordinate Sourcing

**Never use Yandex.Maps `?ll=` parameter as marker coordinates.** For organization URLs (`yandex.ru/maps/org/.../?ll=X,Y`), `?ll=` is the map viewport CENTER, not the organization's pin location. Using it will place markers wrong by 100–300 meters.

**Correct sources (in order of reliability):**
1. **Yandex.Maps `whatshere[point]=` parameter** — these are exact user-picked coordinates
2. **Overpass API** — coordinates from OSM, guaranteed to match OSM tile labels:
   ```bash
   curl -s -H "User-Agent: HermesAgent/1.0" \
     -X POST "https://overpass-api.de/api/interpreter" \
     --data-urlencode 'data=[out:json];(node["name"~"Place"](lat1,lon1,lat2,lon2);way["name"~"Place"](lat1,lon1,lat2,lon2););out center;'
   ```
3. **Nominatim** (`maps_client.py search`) — may fail from server IPs; fall back to Overpass

**Why this matters:** When using OpenStreetMap tiles (Leaflet default), the tile labels (e.g. "Жемчужная пещера") are rendered at the exact OSM coordinates. If your marker uses Yandex `?ll=` coordinates, it will visibly miss the label on the map. The user WILL notice and correct you.

## Overpass API query template

Replace `Place Name` and bounding box with your location:

```bash
curl -s -H "User-Agent: HermesAgent/1.0" \
  -X POST "https://overpass-api.de/api/interpreter" \
  --data-urlencode 'data=[out:json];(node["name"~"Жемчужная|Пляжная|Графский|Штаны"](59.64,30.78,59.68,30.82);way["name"~"Жемчужная|Пляжная|Графский|Штаны"](59.64,30.78,59.68,30.82););out center;' \
  | python3 -c "
import sys,json
d=json.load(sys.stdin)
for e in d.get('elements',[]):
  lat = e.get('lat') or e.get('center',{}).get('lat','')
  lon = e.get('lon') or e.get('center',{}).get('lon','')
  name = e.get('tags',{}).get('name','')
  print(f'{name}: {lat}, {lon}')
"
```

## HTML
```html
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<div id="map" style="height:500px;border-radius:24px"></div>
<div class="map-legend">
  <div class="map-legend-item"><div class="map-legend-dot" style="background:#ff3e6c"></div> 1 — Старт</div>
  <div class="map-legend-item"><div class="map-legend-dot" style="background:#7c4dff"></div> 2 — Точка</div>
  ...
</div>
```

## CSS for legend
```css
.map-legend {
  display:flex; flex-wrap:wrap; gap:12px; margin-top:16px;
  background:var(--surface); border-radius:12px; padding:16px 20px;
  box-shadow:var(--shadow-card); border:1px solid var(--border);
}
.map-legend-item { display:flex; align-items:center; gap:6px; font-size:13px; font-weight:600; }
.map-legend-dot { width:16px; height:16px; border-radius:50%; flex-shrink:0; border:2px solid #fff; box-shadow:0 1px 3px rgba(0,0,0,.3); }
```

## JS — numbered divIcon markers
```javascript
var map = L.map('map').setView([59.657, 30.803], 13);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap contributors', maxZoom: 18
}).addTo(map);

var points = [
  {num:1, name:'Старт', lat:59.6720, lon:30.8004, color:'#ff3e6c'},
  {num:2, name:'Пещера', lat:59.6670, lon:30.8019, color:'#7c4dff'},
  // ...
];

points.forEach(function(p) {
  var icon = L.divIcon({
    className: '',  // empty to avoid default Leaflet styles
    html: '<div style="background:'+p.color+';color:#fff;border-radius:50%;width:28px;height:28px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:13px;font-family:sans-serif;border:3px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.25)">'+p.num+'</div>',
    iconSize: [34, 34],
    iconAnchor: [17, 17],
    popupAnchor: [0, -17]
  });
  L.marker([p.lat, p.lon], {icon: icon}).addTo(map).bindPopup('<b>'+p.num+'</b>. '+p.name);
});

// Optional: connecting line
var latlngs = points.map(function(p) { return [p.lat, p.lon]; });
L.polyline(latlngs, {color:'#7c4dff',weight:2,opacity:0.4,dashArray:'8, 8'}).addTo(map);
```

## Driving Route via OSRM (Road-Following, Not Straight Line)

When the user needs a DRIVING route between two points that follows actual roads, use the free OSRM API. **Never draw a straight line between points and call it a driving route** — the user WILL notice and correct you.

```javascript
// Walking/hiking route (straight line or multi-point, drawn FIRST, underneath)
var walkingLine = L.polyline(pts.map(function(p){return [p.lat,p.lon];}), {
  color:'#3d7a3d', weight:2, opacity:.35, dashArray:'6,6'
}).addTo(map);

// Driving route via OSRM (drawn SECOND, on top with bringToFront)
fetch('https://router.project-osrm.org/route/v1/driving/'+lon1+','+lat1+';'+lon2+','+lat2+'?geometries=geojson&overview=full')
  .then(function(r){return r.json();})
  .then(function(data){
    if(data.code==='Ok'){
      var routeCoords = data.routes[0].geometry.coordinates.map(function(c){return [c[1],c[0]];});
      var driveLine = L.polyline(routeCoords, {
        color:'#c75b39', weight:5, opacity:.85
      }).addTo(map);
      driveLine.bringToFront();
      driveLine.bindPopup('<b>🚗 Автопереезд</b><br>'+Math.round(data.routes[0].distance/100)/10+' км, ~'+Math.round(data.routes[0].duration/60)+' мин');
    }
  });
```

**OSRM URL format:** `https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?geometries=geojson&overview=full`

**Key rules for dual-route maps:**
- Draw walking/hiking route FIRST (it goes underneath)
- Draw driving route SECOND (it goes on top)
- Call `.bringToFront()` on the driving route to ensure it renders above
- Make driving route thicker (weight:5) and more opaque (opacity:.85)
- Make walking route thinner (weight:2) and semi-transparent (opacity:.35)
- Use different colors: warm/solid for driving, cool/dashed for walking
- Fetch driving route coordinates from OSRM — NEVER draw a straight line

**OSRM is free, no API key, and returns GeoJSON with road-following coordinates.** It uses OpenStreetMap road data. For rural Russia, it correctly follows named streets (Советский пр., Володарского, etc.).

## Key decisions
- **divIcon over default markers** — allows arbitrary HTML (numbers, colors) with no external icon files
- **Legend below map, not on it** — stays readable on mobile, doesn't obscure map
- **OpenStreetMap tiles** — free, no API key, works immediately
- **Dashed polyline** — shows route sequence without overwhelming the map

## When to use this vs Yandex iframe
- **Use Leaflet** when: numbered markers, custom colors, labels, route lines, precise coordinate control
- **Use Yandex iframe** when: user wants the familiar Yandex UI (traffic, search, panoramas), only 1-2 markers, no labels needed
