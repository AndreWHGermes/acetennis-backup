---
name: landing-page-builder
description: Build compact mobile-first single-page informational sites with maps, timers, galleries, and i18n. Use when the user asks for a temporary event site, trip page, or info landing with interactive elements.
---

# Landing Page Builder

Build single-page informational sites that are compact, mobile-first, and interactive. Target: event pages, trip planners, group info sites — temporary by nature, no SEO/domain needed.

## Design Rules

- **Mobile-first**: 390px breakpoint, test on phone screenshots
- **Compact**: 30px section padding, minimal whitespace, no `margin-bottom:60px` blocks
- **Symmetrical**: use `grid-template-columns:repeat(3,1fr)` or `2,1fr` for cards/legends; `justify-content:center` for hero-top rows
- **No jumping**: `flex-wrap:nowrap` on desktop for header rows; only wrap on mobile

## Color Palette

Match palette to mood:
- Nature/hiking/caves → earth tones: terracotta `#c75b39`, forest `#3d7a3d`, amber `#e8a840`, cream bg `#fdf8f2`
- Tech/modern → retain user's chosen palette
- Never: neon/synthetic for nature themes

## Interactive Map

Use Leaflet.js + OpenStreetMap tiles. For road routes:
1. **Do NOT use client-side `fetch()` to OSRM** — it may fail silently (CORS, network)
2. Instead, fetch the route server-side with `curl`:
   ```
   curl -s 'https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?geometries=geojson&overview=full'
   ```
3. Extract coordinates, format as `[[lat,lon],...]` and **hardcode into JS**
4. Draw with `L.polyline(coords, {color, weight:5, opacity:.85})`
5. Use `bringToFront()` to ensure route is on top of other lines

## Image Handling

- **Real photos only** — search Yandex Images / Wikimedia, do not use AI-generated images for real locations
- **Test every external URL** with `curl -sL -o /dev/null -w '%{http_code}'` before using
- **Copy to server**: `base64 local.jpg | ssh root@host "base64 -d > /var/www/site/img.jpg"`
- **Prefer local files** over external URLs — external links break
- **Wikimedia URLs**: test directly; `/thumb/.../1280px-...` variants often 404 — use base file URLs

## Interactive Elements

- **Modals**: clickable cards → overlay with full description + photo. `onclick="openCave(id)"` pattern with JS data objects
- **Gallery**: horizontal `overflow-x:auto` + `scroll-snap-type:x mandatory` strip. Images: `width:260px; aspect-ratio:4/3; flex-shrink:0`
- **Countdown timer**: `setInterval` to target date, green→red state change at warn threshold (e.g. 2h before). Use `classList.add('warn')` for CSS animation
- **Language toggle**: `data-i18n` attributes + JS `i18n` object with `ru`/`zh` keys. Save preference in `localStorage`

## Deployment

For this user: deploy to server via SSH pipe:
```
sshpass -p '...' ssh root@host "cat > /var/www/site/index.html" < local.html
```
Serve via Caddy on host, accessible at `http://IP:PORT/site/`.

## Pitfalls

- **Client-side OSRM fetch**: CORS or network issues cause silent failure → route never drawn. Always hardcode.
- **Wikimedia thumb URLs**: `/thumb/X/Y/file.jpg/1280px-file.jpg` often 404 even though base file exists. Use base path.
- **nav display:none on mobile**: legacy CSS may hide navigation. Replace with `overflow-x:auto` for scrollable nav.
- **flex-wrap:wrap on desktop hero rows**: causes elements to jump to new lines unpredictably. Use `nowrap` on desktop, `wrap` only on mobile.
- **Missing data-i18n attributes**: applyLang() queries `[data-i18n]` but if elements lack the attribute, they stay in default language.
