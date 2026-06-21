---
name: event-landing-page
description: Build compact single-page sites for events/trips with Leaflet maps, OSRM road routing, weather, collapsible modals, galleries, schedules, and checklists.
---

# Event Landing Page

Single-page site for group events: trips, hikes, meetups. One HTML file, no build step.

## Map routing (critical)

Never use straight-line polylines. Use OSRM road routing API:

```js
fetch('https://router.project-osrm.org/route/v1/driving/'+lon1+','+lat1+';'+lon2+','+lat2+'?geometries=geojson&overview=full')
  .then(r => r.json())
  .then(data => {
    var coords = data.routes[0].geometry.coordinates.map(c => [c[1], c[0]]);
    L.polyline(coords, {color:'#c75b39', weight:4, opacity:.7}).addTo(map);
  });
```

- Coordinates: lon,lat (NOT lat,lon). Separator: semicolon. Free, no key.
- Response: GeoJSON with road-following geometry. Swap [lon,lat] to [lat,lon] for Leaflet.

## Weather block

Three equal cards: `grid-template-columns: repeat(3, 1fr)`. Each: flex column, centered. One-line description (conditions + wind). Never add humidity/UV/water temp unless asked.

## Design

- Compact: 30px section padding, tight grid gaps
- Symmetrical: CSS Grid 1fr, flexbox centering for equal card heights
- Warm earthy palette for outdoor events: terracotta + forest green + amber
- Fonts: Manrope (body) + Space Grotesk (headings)

## What-to-bring

Each item: icon + title + practical reasoning (why, not just what).

## Yandex Navigator deep links

```
https://yandex.ru/navi/?whatshere%5Bpoint%5D=<lon>%2C<lat>&whatshere%5Bzoom%5D=15
```

## Image transfer

User images to server: base64 encode → ssh pipe → decode to static dir.

## Pitfalls

- Yandex ?ll= is map center, not object coords
- Wikimedia 403 on HEAD but works in img tags
- Browser cache: append ?v=N
- Don't add weather meta unless asked — user will tell you to remove it
