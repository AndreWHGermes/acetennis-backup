# Landing Page Pattern (Single-Page Info Site)

## When to use
Building a temporary informational single-page site for an event, trip, or group — NOT a dashboard or business schema. The user wants ONE page with all info, no navigation complexity.

## Typical sections (in order)
1. **Hero** — title, date badge, 2-line description, 1-2 action buttons (nav links to external maps/navigators)
2. **Weather** — 3 compact cards (morning/day/evening) in a `grid-template-columns: repeat(3,1fr)` with icon + temp + one-line detail. NO metadata block below (humidity, UV, etc. — users want it compact)
3. **Map** — Leaflet.js with OpenStreetMap tiles, numbered markers, legend grid, route polyline
4. **Cards grid** — clickable cards opening modals with full description + photo. Grid: `repeat(3,1fr)` on desktop, 2 on mobile
5. **Schedule** — 2-column grid of info cards with time + description
6. **History/Legends** — clickable preview cards → modals with full text
7. **Gallery** — horizontal scroll strip (`overflow-x:auto; scroll-snap-type:x mandatory;`) with images, clickable to fullscreen in modal. Label: "Галерея фото • N кадров • листайте →"
8. **Equipment checklist** — 2-column grid of icon cards
9. **Participants** — auto-fill grid + total box
10. **CTA** — gradient banner with phone number

## Spacing
- Section padding: `30px 0` (compact, not 60px)
- Gap between cards: `8-10px`
- No empty vertical space — user hates it

## Color scheme for nature/adventure sites
- Primary: warm terracotta/rust (#C75B39) — evokes cave walls, earth
- Secondary: forest green (#3D7A3D) — nature
- Accent: amber/gold (#E8A840) — sun, warmth
- Background: warm cream (#FDF8F2)
- NO blue, NO violet, NO neon — feels synthetic

## Image hosting
- Prefer local files on the server over external URLs
- Wikimedia Commons: only use URLs you've verified with curl (200 response)
- NEVER guess Wikimedia filenames — most guessed names 404
- `/thumb/.../1280px-...` URLs are fragile — the file may not exist at that resolution
- Transfer images to server via base64: `base64 local.jpg | ssh ... "base64 -d > remote.jpg"`
- `cat > file` through sshpass silently corrupts binaries — always use base64

## Navigation buttons in hero
Replace generic "Карта маршрута" / "Что посмотреть" with actionable buttons:
- "Базовая точка 1: [name]" → Yandex Navigator deep link
- "Базовая точка 2: [name]" → Yandex Navigator deep link
Each button opens external navigator app on mobile.
