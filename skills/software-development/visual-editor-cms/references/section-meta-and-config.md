# Section metadata + global config patterns

## Per-section: icon + menuDesc

Fields added to sections.json:

```json
{
  "id": "fs-first",
  "title": "Первое занятие",
  "icon": "target",
  "menuDesc": "Пошаговая инструкция",
  "category": "main",
  "order": 0
}
```

**Admin UI:** Each section card shows icon (lucide, rendered inline) + title + optional menuDesc (small text below title). Click ⚙️ opens edit modal with icon picker.

**Build injection:** `build.php` reads `s.icon` and `s.menuDesc` from sections.json and renders them in the menu HTML.

## Global config: data/config.json + api/config.php

Structure: header (logo SVG, schoolName, subtitle), footer (enabled, html), contacts (telegramUrl, maxUrl, phone, news URLs), booking (ios, android, rustore, web URLs).

Build injects via str_replace placeholders:
- `MHEADER:HEADER_PLACEHOLDER` — header HTML
- `MFOOTER:FOOTER_PLACEHOLDER` — footer HTML  
- `MCONTACTS:CONTACTS_MODAL` — bottom sheet for contacts
- `MBOOKING:BOOKING_MODAL` — bottom sheet for booking

## Bottom sheet CSS/JS pattern

```css
.modal-overlay { position:fixed; inset:0; z-index:3000; background:rgba(0,0,0,0.35);
  display:flex; align-items:flex-end; justify-content:center;
  opacity:0; visibility:hidden; transition:opacity .35s, visibility .35s; }
.modal-overlay.open { opacity:1; visibility:visible; }
.modal-panel { background:var(--surface); width:100%; max-width:480px;
  border-radius:16px 16px 0 0; transform:translateY(100%);
  transition:transform .4s cubic-bezier(0.32,0.72,0,1); }
.modal-overlay.open .modal-panel { transform:translateY(0); }
```

Touch drag-to-dismiss: track `touchstart→touchmove` on `.modal-panel`, if `dy > 120` → close.

## Lucide icon picker

Add `<script src="/js/lucide.min.js">` to admin panel. Create modal with grid of icons. Filter by name. Click selects, calls `lucide.createIcons()` to render. z-index: 3000 to layer above edit modals.
