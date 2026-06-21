# Leaflet + OSRM Road Routing (Pre-Fetch Pattern)

## When to use
Building a single-page site with an interactive Leaflet/OpenStreetMap that needs a driving route following actual roads (not a straight line).

## The Problem
Client-side `fetch()` to OSRM API fails silently:
- CORS restrictions in some mobile browsers
- Network timing issues (page loads before fetch completes)
- User sees nothing — or worse, sees the dashed walking polyline and thinks it's the driving route

**Never rely on client-side fetch for routing in production.** The route must be embedded in the page.

## Pattern: Pre-fetch + Hardcode

### Step 1: Fetch coordinates server-side
```bash
curl -s 'https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?geometries=geojson&overview=full' \
  | python3 -c "
import sys,json
d=json.load(sys.stdin)
coords=d['routes'][0]['geometry']['coordinates']
js='['+','.join(f'[{c[1]:.6f},{c[0]:.6f}]' for c in coords)+']'
print(f'// {len(coords)} points, {d[\"routes\"][0][\"distance\"]/1000:.1f}km')
print(js)
"
```

### Step 2: Embed in JS (before map code)
```javascript
// Hardcoded OSRM route — no fetch, no async, guaranteed to render
var driveCoords = [[59.671907,30.800409],[59.671852,30.800569],...];
var driveLine = L.polyline(driveCoords, {
  color:'#c75b39', weight:5, opacity:.85
}).addTo(map);
driveLine.bindPopup('<b>🚗 Маршрут</b><br>4,3 км, ~6 мин');
```

### Step 3: Layer order matters
- Draw walking/dashed routes FIRST (underneath)
- Draw driving route SECOND (on top)
- Thicker line (weight:5), higher opacity (0.85) for driving route

## OSRM API notes
- Public endpoint: `https://router.project-osrm.org/route/v1/driving/...`
- Returns GeoJSON with `routes[0].geometry.coordinates` as `[lon, lat]` pairs
- Leaflet expects `[lat, lon]` — swap in the map
- Free, no key required, but rate-limited
