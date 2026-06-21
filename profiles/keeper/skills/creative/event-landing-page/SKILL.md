---
name: event-landing-page
description: Build compact single-page informational sites for events, trips, hikes, or meetups. Map + weather + gallery + schedule — all on one scrollable page.
---

# Event Landing Page Builder

Build a single-page informational site for an event (hike, trip, meetup, excursion). The user provides event details; you deliver a complete HTML page with map, weather, schedule, gallery, participant list, and gear checklist.

## Triggers

- "сделай сайт для похода / мероприятия / встречи"
- "нужна страница с информацией для участников"
- "временный сайт на выходные"
- Any request for a compact single-page event microsite

## Structure (top to bottom)

1. **Header** — sticky, logo (EVENTNAME YEAR), nav links to sections
2. **Hero** — badge with date, h1 title, 1-2 sentence description, 2 action buttons (nav links or Yandex Navigator deep links)
3. **Weather** — 3-column grid: Morning / Day / Evening temps + meta row (humidity, UV, water temp, daylight)
4. **Map** — Leaflet.js + OpenStreetMap tiles, numbered markers, dual polyline (solid = driving, dashed = walking)
5. **Points of interest** — clickable cards in 3×2 grid, each opens modal with 3-paragraph description + photo
6. **Schedule** — 2×2 grid of info cards with time + description
7. **History/context** — expandable cards, "Read more →" opens modal
8. **Gallery** — horizontal scroll strip, 10 images, `scroll-snap-type: x mandatory`
9. **Gear checklist** — 2-column grid of icon + title + description cards
10. **Participants** — grid of family cards + total counter box
11. **CTA** — gradient section with meeting time, phone button
12. **Footer** — logo + "Временный сайт • дата"

## Color scheme selection

For nature/outdoor events: warm earthy tones work better than synthetic neons.
- **Primary**: terracotta/rust `#c75b39` — warmth, earth, adventure
- **Secondary**: forest green `#3d7a3d` — nature, trails, outdoors
- **Accent**: amber/gold `#e8a840` — sun, highlights, warmth
- **Background**: warm cream `#fdf8f2`
- **Text**: dark brown `#2c2218`

Ask the user if they have a preference. The "Neon Lab" palette (`#FF3E6C` / `#7C4DFF` / `#00E5FF`) works for tech/SaaS but feels wrong for nature.

## Map with dual routes

Use Leaflet.js + OpenStreetMap tiles (not Yandex embedded — markers drift due to `?ll=` being map center, not object coords).

Two polylines on the same map:
```js
// Driving route: solid thick line
L.polyline([[start.lat,start.lon],[end.lat,end.lon]], {
  color:'#c75b39', weight:4, opacity:.7, dashArray:null
}).addTo(map).bindPopup('<b>🚗 Автопереезд</b><br>N минут');

// Walking route: dashed thin line through all points
L.polyline(allPoints, {
  color:'#3d7a3d', weight:2, opacity:.4, dashArray:'8,8'
}).addTo(map);
```

Coords from Overpass API or Yandex Maps `?whatshere%5Bpoint%5D=lon,lat` parameter (extract from URL, not `?ll=`).

## Weather data

Navigate to `https://yandex.ru/pogoda/ru/10865/details?lat=LAT&lon=LON`, click "На завтра" in the menu, extract morning/day/evening/night temps, humidity, UV index, water temp, daylight hours from the page snapshot. Embed as static HTML — no API needed for a weekend site.

## Navigation deep links

For Yandex Navigator:
```
https://yandex.ru/navi/?whatshere%5Bpoint%5D=LON%2CLAT&whatshere%5Bzoom%5D=15
```

For Yandex Maps route between two points:
```
https://yandex.ru/maps?rtext=LAT1%2CLON1~LAT2%2CLON2&rtt=auto
```

## Photo sourcing for Russian locations

- **Wikimedia Commons**: URLs work in `<img>` tags even though `curl -I` returns 403. Use direct `upload.wikimedia.org/wikipedia/commons/...` URLs.
- **Yandex Images**: Thumbnail URLs from `avatars.mds.yandex.net` with `&n=13` are tiny (4-6 KB). Full-size extraction is unreliable from headless browser.
- **Fallback**: Ask user to send photos if real location shots are critical (especially for monuments).

## Pitfalls

- **`?ll=` in Yandex URLs is map CENTER, not point coords.** Use `?whatshere%5Bpoint%5D=lon,lat` for precise locations.
- **Weather block must go between hero and map**, not after gallery. User expects it at the top.
- **Weather cards must have equal height.** Use `min-height` + `display:flex; align-items:center; justify-content:center` to keep them symmetrical.
- **Cloud Code breaks JavaScript template literals in onclick.** Use string concatenation: `'<div onclick="fn(' + i + ')">'` instead of `` `<div onclick="fn(${i})">` ``.
- **Gallery needs `scroll-snap-type: x mandatory`** for smooth horizontal swipe on mobile.
- **Power bank is not always needed** — ask before including. For short trips (few hours), it's unnecessary.
- **Don't use `text-decoration: line-through`** — mark completed items with gray color instead.

## Deployment

```bash
# Copy HTML to server
sshpass -p 'PASSWORD' ssh root@HOST "cat > /var/www/sablino/index.html" < local.html

# Access at
http://HOST_IP:PORT/sablino/
```

No DNS/SSL needed for temporary weekend sites — plain HTTP with IP is sufficient.
