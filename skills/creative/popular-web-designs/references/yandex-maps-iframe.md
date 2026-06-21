# Yandex Maps Widget — iframe Embedding

For embedding Yandex Maps in HTML pages without API keys. Uses the free
`yandex.ru/map-widget/v1/` endpoint.

## Single Point

```
https://yandex.ru/map-widget/v1/?ll=LON,LAT&z=ZOOM&pt=LON,LAT,pm2rdm
```

- `ll` — center coordinates
- `z` — zoom level (1-19, 14-15 is good for regional views)
- `pt` — point marker: `lon,lat,style`
  - `pm2rdm` — red marker
  - `pm2blm` — blue marker
  - `pm2gnm` — green marker
  - `pm2ywm` — yellow marker

## Multiple Points

Separate points with `~`:

```
https://yandex.ru/map-widget/v1/?ll=CENTER_LON,CENTER_LAT&z=14&pt=lon1,lat1,pm2rdm~lon2,lat2,pm2blm
```

Set `ll` and `z` to frame both/all points in the viewport. Use a midpoint
for `ll` and a zoom that shows the full spread.

## iframe HTML

```html
<div class="map-wrap">
  <iframe
    src="https://yandex.ru/map-widget/v1/?ll=30.8,59.67&z=14&pt=30.8004,59.6720,pm2rdm~30.7989,59.6591,pm2blm"
    style="width:100%;height:450px;border:none;display:block">
  </iframe>
</div>
```

Style the wrapper with border-radius and box-shadow to match the page design.

## Getting Coordinates

- From a Yandex Maps URL: the `ll=` parameter contains `lon,lat`
- **⚠️ PITFALL:** `?ll=` in Yandex Maps **organisation pages** (e.g. `/org/peshchera/.../?ll=...`)
  is the **map viewport center**, NOT the organisation's actual coordinates. Using these
  for markers places them in the wrong location — sometimes 100–200 m off. **Only use
  `ll=` from `whatshere[point]=` links** (where the user explicitly right-clicked and
  copied coordinates), or from the URL bar after manually placing a pin.
- The `whatshere` parameter format (from "What's here?" links) IS accurate — it encodes
  the exact point the user selected: `whatshere[point]=lon,lat`
- **Better approach for Russian-language sites:** skip Yandex iframes entirely and use
  Leaflet.js + OpenStreetMap tiles. OSM has labelled features (cave names, parks,
  waterfalls) whose coordinates can be queried via the Overpass API. Markers placed
  at OSM coordinates will align with the visible labels on the map — no guesswork.
  See `references/leaflet-osm-map.md` for the full pattern.

## Overpass API for Accurate OSM Coordinates

When Yandex URLs give wrong coordinates, query Overpass API for OSM features:

```bash
curl -s -H "User-Agent: AppName/1.0" \
  -X POST "https://overpass-api.de/api/interpreter" \
  --data-urlencode 'data=[out:json];(node["name"~"Жемчужная|Графский"](lat_min,lon_min,lat_max,lon_max););out center;'
```

Returns accurate lat/lon for named features that align with OSM tile labels.

## Leaflet.js + OSM Alternative

When you need numbered markers, popups, connecting lines, or guaranteed correct
placement, replace Yandex iframes with Leaflet.js. See `references/leaflet-osm-map.md`.
