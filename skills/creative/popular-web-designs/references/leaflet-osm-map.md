# Leaflet.js + OpenStreetMap — Interactive Map Pattern

Replace Yandex Maps iframes with Leaflet.js + OSM tiles for full control over
markers, numbering, popups, and connecting lines. No API key needed.

## Why This Over Yandex iframes

| Issue | Yandex iframe | Leaflet + OSM |
|---|---|---|
| Marker accuracy | `?ll=` from org pages = center, not point | Overpass API returns exact feature coords |
| Numbered markers | Not supported | `divIcon` with custom HTML |
| Popup labels | Limited | Full `bindPopup()` with HTML |
| Connecting lines | No | `L.polyline()` with dash arrays |
| Multi-point legend | Must add manually outside iframe | Fully controllable |
| Cyrillic labels | Relies on Yandex tile labels | OSM tiles have Cyrillic labels |

## Minimal Setup

```html
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

<div id="map" style="height:400px;border-radius:24px;overflow:hidden"></div>

<script>
var map = L.map('map').setView([59.657, 30.803], 13);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap', maxZoom: 18
}).addTo(map);
</script>
```

## Numbered Circle Markers

```javascript
var points = [
  {n:1, t:'Старт', lat:59.6719, lon:30.8004, c:'#ff3e6c'},
  {n:2, t:'Пещера', lat:59.6685, lon:30.8001, c:'#7c4dff'}
];

points.forEach(function(p){
  var icon = L.divIcon({
    className: 'num-marker',
    html: '<div style="background:'+p.c+';color:#fff;border-radius:50%;'+
          'width:28px;height:28px;display:flex;align-items:center;'+
          'justify-content:center;font-weight:800;font-size:13px;'+
          'border:3px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.25)">'+
          p.n+'</div>',
    iconSize: [34, 34], iconAnchor: [17, 17], popupAnchor: [0, -17]
  });
  L.marker([p.lat, p.lon], {icon: icon})
    .addTo(map)
    .bindPopup('<b>'+p.n+'</b>. '+p.t);
});
```

## Connecting Route Line

```javascript
var latlngs = points.map(function(p){ return [p.lat, p.lon]; });
L.polyline(latlngs, {
  color: '#7c4dff', weight: 2, opacity: 0.35, dashArray: '8, 8'
}).addTo(map);
```

## Legend Below Map

```html
<div class="map-legend">
  <div class="map-legend-item">
    <div class="map-legend-dot" style="background:#ff3e6c"></div>
    1 — Старт
  </div>
  <!-- repeat for each point -->
</div>
```

CSS:
```css
.map-legend { display:flex; flex-wrap:wrap; gap:12px; margin-top:14px;
  background:#fff; border-radius:12px; padding:14px 18px; }
.map-legend-item { display:flex; align-items:center; gap:6px;
  font-size:12px; font-weight:600; }
.map-legend-dot { width:14px; height:14px; border-radius:50%;
  flex-shrink:0; border:2px solid #fff;
  box-shadow:0 1px 3px rgba(0,0,0,.3); }
```

## Getting Accurate Coordinates via Overpass API

Yandex `?ll=` from org pages is the MAP CENTER, not the point. Use Overpass:

```bash
curl -s -H "User-Agent: AppName/1.0" \
  -X POST "https://overpass-api.de/api/interpreter" \
  --data-urlencode 'data=[out:json];(node["name"~"Жемчужная"](59.64,30.78,59.68,30.82););out center;'
```

Bounding box: `(south_lat,west_lon,north_lat,east_lon)`. Returns lat/lon for features
that align with OSM tile labels — markers placed here will sit exactly on the visible text.

## Mobile

CSS adjustments:
```css
@media(max-width:768px) {
  #map { height:320px; }
  .map-legend { gap:8px; padding:10px 14px; }
  .map-legend-item { font-size:11px; }
}
```
