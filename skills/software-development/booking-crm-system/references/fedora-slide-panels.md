# Fedora-style Slide Panels — UI Reference

## Origin

This user (Андрей) pointed to **Фёдор's tennis school site** at `http://91.132.57.16:8093/start/` as a reference for the desired UI pattern. The key features:

1. **Single page with left sidebar menu** — no page reloads, no URL changes
2. **Right panel** slides in from the right at ~85% width — the underlying page stays visible as a second layer
3. **Bottom sheet** slides up from below for contacts/info — can be swiped down to dismiss
4. **Touch swipe** to close both panel types (swipe left for right panel, swipe down for bottom sheet)
5. **No Lucide CDN** — emoji icons only (avoid CDN-dependent invisible navigation)

## Implementation (from Тело в балансе — live at `/opt/data/builder/tele-v-balance/`)

### Files changed in this session

| File | Change |
|------|--------|
| `index.html` | Complete rewrite: new main page with left sidebar menu + panels |
| `style.css` | Added ~500 lines: `.main-layout`, `.side-menu`, `.panel-slide`, `.bottom-sheet`, `.panel-overlay`, `.quick-action-btn`, mobile responsive |
| `app.js` | Changed `redirectToCabinet()` — clients go to `/booking/` (new index.html), not `/booking/client/dashboard.html` |

### HTML structure

```
┌──────────────────────────────────────────────────┐
│  .main-layout (flex)                             │
│  ┌────────────┬─────────────────────────────────┐│
│  │ .side-menu │ .main-content-area               ││
│  │  280px     │  welcome-block + quick-actions   ││
│  │  logo      │                                  ││
│  │  user info │  📅 Календарь → openPanel()     ││
│  │  menu list │  📋 Мои занятия → href          ││
│  │  logout    │  📞 Контакты → openBottomSheet() ││
│  └────────────┴─────────────────────────────────┘│
│                                                    │
│  .panel-overlay + .panel-slide (z-index: 1000+)    │
│  .bottom-sheet-backdrop + .bottom-sheet (1100+)    │
└──────────────────────────────────────────────────┘
```

### Key CSS variables (SaaS-dashboard style, Option B)

```css
:root {
  --header-bg: #1A1F36;
  --bg: #F8F9FA;
  --primary: #FF6B35;
  --primary-hover: #e55a2b;
  --primary-light: #fff0e8;
  --card-bg: #FFFFFF;
  --border: #E5E7EB;
  --card-radius: 16px;
  --card-shadow: 0 4px 12px rgba(0,0,0,0.05);
  --font-family: 'Inter', -apple-system, sans-serif;
}
```

### Mobile adaptation

- **≤768px**: sidebar becomes a slide-out drawer (hamburger button), panels go full-width
- **Sidebar**: `transform: translateX(-100%)` → `translateX(0)` when `.open`
- **Right panel**: `width: 100%` override (no max-width)
- **Bottom sheet**: `max-height: 85vh`

### How redirectToCabinet routes (post-login)

```javascript
if (role === 'admin' || role === 'director') {
    window.location.href = '/booking/admin/dashboard.html';
} else if (role === 'client') {
    window.location.href = '/booking/';  // new index.html
}
```

### Pitfall: index.html must guard for unauthenticated users

The new index.html immediately checks `isLoggedIn()` and redirects to login.html if no token:

```javascript
if (!isLoggedIn()) {
    window.location.href = '/booking/login.html';
    return;
}
```

Without this, users without a session see a broken page with empty user info.

### Pitfall: stale redirectToCabinet changes

After changing redirectToCabinet for clients (from `/booking/client/dashboard.html` to `/booking/`), verify that:
- `login.html` inline redirect after successful auth also uses `redirectToCabinet()` (not hardcoded path)
- Admin pages don't redirect clients to `/booking/` (admins still go to `/booking/admin/dashboard.html`)
- The `init()` guards on login.html still redirect logged-in users appropriately
