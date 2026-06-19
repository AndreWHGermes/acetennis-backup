# CRM Architecture — Staircase Project

## Current Architecture (15.06.2026)

### Canvas (Interactive CRM Diagram)
- **URL:** https://app.spbstairs.info/schema/
- **Password:** 12345 (saved in localStorage as `sas`)
- **Technology:** Pure SVG + vanilla JavaScript (NOT Excalidraw/tldraw)
- **Why SVG not Excalidraw:** Excalidraw 0.17.6 has React 18 incompatibility (`o.forEach is not a function`) causing mobile crashes. Pure SVG has zero JS errors, loads instantly, and works on all devices.
- **Touch support:** `touch-action: none` on canvas + `preventDefault()` on touch events for pan/zoom.

### Diagram Structure (v2.0)
The CRM schema is organized around a central horizontal client journey:

```
📡 Источники и касания → 🔄 Воронка продаж → ✅ Закрытая сделка
         ↓                       ↓                    ↓
   👥 Роли и зоны         💰 Этапы оплаты       📎 Документы
   ответственности         и финансы
         ↓
   🪵 Материалы | 🏷️ Каталог | 🚛 Зоны доставки
   🤝 Партнёры  | ↪️ Причины отказа | 📐 Легенда
```

### SVG ViewBox: 2200×1300
Fonts: 9-13pt (bumped from 7-9pt after user feedback about readability)
Colors: Tailwind-inspired pastel palette with strong contrast

## Development History

### What Didn't Work
1. **Excalidraw 0.17.6 + React 18** — `o.forEach is not a function` error, schema disappears on mobile
2. **Excalidraw + React 17** — still has lingering console errors, mobile unreliable
3. **tldraw 2.4.1** — too heavy for simple diagram needs, React 19 conflicts
4. **Docker `:ro` volumes** — `docker cp` fails silently; write directly to host path

### What Works
- Pure SVG inline in HTML — 27KB, no CDN, no React, instant load

## Next Phase (Planned)
User wants to:
1. Look at the diagram together on tablet
2. Dictate logic — I add/connect blocks in the SVG
3. Development priority based on diagram structure:

### Development Priority (proposed by Hermes)
**Phase 1 — Core:** Lead intake → Client card → Status funnel → Admin + Manager roles
**Phase 2 — Deal:** Measurement → KP → Contract → Prepayment → Production → Delivery → Installation → Act
**Phase 3 — Supporting:** Documents (PDF gen) → Finance (payment stages, commissions) → Other roles (Surveyor, Manufacturer)
**Phase 4 — Marketing:** Sources → Touchpoints → Conversion analytics → Partners

## Tech Stack for App
- **DOMAIN:** spbstairs.info (app.spbstairs.info for CRM, schema/ for canvas)
- **Backend:** Python FastAPI (port 8765)
- **Frontend:** Static HTML/CSS/JS (Nginx on port 8760)
- **Database:** PostgreSQL (or SQLite for prototype)
- **Auth:** Phone + PIN → Telegram integration planned
