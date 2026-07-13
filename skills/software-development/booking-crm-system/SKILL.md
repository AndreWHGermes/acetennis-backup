---
name: booking-crm-system
category: software-development
description: Build full-stack booking/CRM web apps for sports clubs, gyms, studios — FastAPI + SQLite + static HTML/JS frontend. Covers reverse-engineering reference apps from APK, design replication in Sport Priority style, deployment behind nginx on Timeweb.
tags: [booking, crm, fastapi, sqlite, auth, fullstack, apk-analysis, nginx-proxy]
---

# Booking / CRM System Builder

Build a complete booking + CRM web app for a sports club. Covers the full pipeline: reference app analysis → architecture → backend → frontend → admin panel → deployment.

## Trigger

User says: «сделай систему бронирования как у X», «нужен личный кабинет с абонементами», «сделай CRM для клуба», «перебери систему под новый функционал», **«как у Фёдора»** / **«в стиле Fedora»** (referring to the slide-panel UI from the tennis school site at port 8093), предоставляет полный ТЗ с ролями и экранами (см. «ASCII wireframe protocol» ниже).

## Step 0 — Spec-first workflow (REQUIRED — this user)

**This user (Андрей Вишня) requires a documentation-first approach. Do NOT jump to code.**

**Correct workflow (MANDATORY):**
1. **Propose a volume structure** (titles of each spec volume) for user approval *before writing anything*
2. **Write a complete multi-volume specification** (Tom 1–N) covering concept, backend, UI/UX, API, deployment
3. **Present the full spec for critique** — let the user read and correct
4. **Get oral sign-off** («да, делай», «утверждаю»)
5. **Only then dispatch subagents for code**

**Wrong workflow (gets corrected every time):**
- Start coding from initial understanding ← DON'T
- Fix bugs as user reports them ← causes endless rework («постоянные переработки»)
- Skip documentation ← user explicitly complained
- Build a prototype without a written plan ← leads to «всё это очень тяжело для понимания»

### Pitfall: spec document overrides code reading — always trust the spec

**Scenario:** User pastes a complete tech spec document and says «разберись» / «сделай по спец-ции». The current code on the server partially matches the spec but has differences.

**Correct behaviour:**
1. **Read the spec first.** It is the source of truth, not whatever is currently running on the server.
2. **Compare spec vs current code systematically** — document the gaps before touching anything.
3. **Add the new endpoint/feature per spec** — do NOT modify existing endpoints to match unless explicitly told. Leave old endpoints intact for backward compatibility.
4. **Do NOT answer questions from memory** ("the master password is X") when the spec document says something different — the spec supersedes.

**Wrong behaviour (got corrected this session):**
- Answering auth questions from stale memory of previous code
- Assuming "the current code is close enough, I'll just adjust it a little"
- Referencing old env values (SuperSecret999!) when the spec defines new ones (Sup3rS3cr3tP@ssw0rd!2026)

### SQLite migration pattern

When adding new columns to an existing SQLite schema, `ALTER TABLE ADD COLUMN` raises `OperationalError` if the column already exists. Safe pattern:

```python
try:
    conn.execute("ALTER TABLE users ADD COLUMN is_owner INTEGER DEFAULT 0")
except sqlite3.OperationalError:
    pass  # column already exists
```

Place this right after the `CREATE TABLE IF NOT EXISTS` block inside `get_db()`, before the `yield`, so it runs on every server start. This avoids needing explicit migration tooling when evolving schemas by adding columns. Does NOT handle column removals or type changes — SQLite doesn't support those via ALTER.

### Brand discovery protocol (learned from 3 correction rounds)

**When the user says "this is wrong" about the business name/type:**

1. **Assume you DON'T know the correct answer.** The user may be showing you completely new reference material (PDF, screenshot, link) that contradicts everything you previously assumed.
2. **Ask for the exact name/documentation immediately.** Do NOT guess or infer from context.
3. **CRITICAL: distinguish "this is the CORRECT brand" from "this is what's WRONG on the server."** When the user sends a PDF/screenshot with the message "Я это вижу" (I see this), or "опять X" (again X), they are showing you what's CURRENTLY on the site (the wrong content), NOT specifying what it should be. The PDF/screenshot is evidence of the problem, not the solution. Only change branding based on the ORIGINAL project specification or explicit user statement, never based on evidence of wrong content.
4. **Check ALL files after each correction.** A name change affects: `<title>`, logo text, sidebar labels, page headers, footer text, JS comments, CSS header comments, client nav links, admin nav, login card subtitle, and HTML `<h1>` elements.
5. **Never assume a name correction is the last one.** The user may refine the name 2-3 times (FitClub → Тело в балансе → Теннисная школа Ace). Each round is cheap if done right, expensive if you also fix broken JS from aggressive sed.
6. **After the third correction, you MUST re-read the actual source material** (the original project spec, the original user message that started the project) before proceeding — you're clearly working from wrong assumptions. If the original spec says "фитнес клуб «Тело в балансе»" and the user sends a PDF titled "Теннисная школа Ace" saying "Я это вижу" — the PDF is what's wrong on the server, not the correct brand.
7. **Always grep for ALL possible leftover names** after branding changes. Subagent-generated code may contain generic placeholders (fitness, FitClub, Фитнес-клуб, Club, club) that were never explicitly set by the user:
   ```bash
   grep -rn "Фигнес\|Фитнес\|fitness\|Fitness\|Club\|club\|fit\|Fit" --include="*.html" --include="*.css" --include="*.js" .
   ```
8. **Documentation comment suffix**: When a subagent or earlier session chose a name, the SKILL.md's project history records that the name changed. Future agents reading the skill will see this: `references/bodybalance-tom-spec-reference.md` contains a complete spec for an earlier project that had a different name — this is normal; the reference captures the PROCESS, not the project.

**Volume template:**
```markdown
# Project Name — Том N. VOLUME TITLE

**Версия:** X.X
**Статус:** Draft / Approved
**Дата:** YYYY-MM-DD

---
```

Save all volumes as `/opt/data/builder/<project>-tom<N>-<name>.md` before any code. See `references/bodybalance-tom-spec-reference.md` for a live example.

## Step 1 — Analyze reference app (if APK available)

> **Before writing any code**, complete Step 0 (spec-first workflow). The spec produced in Step 0 lives in `/opt/data/builder/<project>-tom*.md` files.

```python
import zipfile, re

# Extract XAPK (it's a ZIP containing .apk + config)
with zipfile.ZipFile('file.xapk') as z:
    # Extract main APK
    data = z.read('com.example.app.apk').decode('utf-8', errors='replace')

# Find API endpoints
urls = re.findall(r'https?://[^"\'\\ ]+', data)

# Find routes
routes = re.findall(r'path:\s*"([^"]+)"', data)  # Angular/Ionic
# or
routes = set()
for m in re.finditer(r'["\'](/(?:api/)?[\w-]+(?:/[\w-]+)+)["\']', data):
    routes.add(m.group(1))

# Find colors, fonts, design tokens from CSS
css = extract from APK assets
```

**Key things to extract from APK:**
- API endpoints (base URL, paths)
- Route/page structure (all screens)
- Design system: colors (`#5f498f`, `#d62445`), fonts (`Comfortaa`), gradients
- Feature map (subscriptions, cart, chat, certificates, etc.)
- Firebase config (if present)

## Step 2 — Define scope (adapt to client's actual needs)

Not all Sport Priority features are needed for a single-club single-service setup. Trim:
- Remove: search, map, multi-club, certificates, payment gateways
- Keep: auth, calendar booking, subscriptions/abonements, profile, history, admin panel

## Step 3 — Architecture (v3 — see also Step 14)

```
/opt/data/builder/
├── server.py              # FastAPI + SQLite + JWT auth (v3: password + roles)
├── settings.json          # club settings (equipment, hours, passes, closed days)
├── booking.db             # SQLite DB (auto-created)
├── tele-v-balance/
    ├── style.css          # Design system CSS
    ├── app.js             # Shared JS helpers (API, auth, routing)
    ├── login.html         # Login page (phone + password, first-run setup)
    ├── index.html         # Post-login main page (client UI with slide panels, or auth guard → redirects to login.html if no token)
    ├── client/
    │   ├── dashboard.html # Calendar month view with color-coded days
    │   ├── bookings.html  # My bookings table with cancel
    │   ├── teachers.html  # Teacher cards with photos + call
    │   └── about.html     # Club info, rules, abonement options
    └── admin/
        ├── dashboard.html # Dashboard + navigation menu
        ├── schedule.html  # Two-mode calendar (clients/employees)
        ├── clients.html   # Client list with filters + card view
        ├── teachers.html  # Teacher profile management
        ├── settings.html  # Work hours, cancel rules, abonement types
        └── technical.html # Admin management (director only)
```

## Step 4 — Backend (server.py)

FastAPI with these endpoint groups:

**Auth** (phone-only — NO SMS codes):
- `POST /api/auth/login` — `{phone}` → `{exists:bool, token?, user?, redirect}` — check if user exists
- `POST /api/auth/register` — `{phone, name}` → `{token, user, redirect}` — new user
- `POST /api/auth/admin-login` — `{code}` → `{token, is_admin, redirect}` — admin by special code (default "9999", configurable in settings)
- `GET /api/auth/me` — verify JWT, return user data
- `GET /api/auth/verify` — check token validity, return `{user}` or `{is_admin}`

**Bookings**: `POST /api/book` (check slot conflict on date+time+equip_id, check user's abonement limit), `POST /api/book/bulk` (multiple slots in one call with preview), `GET /api/bookings?date=`, `POST /api/book/cancel/{id}`, `GET /api/my-bookings` (by JWT user)

**Abonements**: `POST /api/abonement/assign` (admin: user_id, type, sessions_count), `GET /api/abonements`

**Admin**: `GET /api/clients`, `GET /api/clients/{id}`, `GET /api/bookings/all`, `PUT /api/bookings/{id}/status`, `GET /api/stats`, `GET /api/today`
- `GET /api/admin/export-clients` — CSV of all clients
- `POST /api/admin/import-clients` — CSV phone+name bulk import

**Config**: `GET /api/settings`, `POST /api/settings`

**Health**: `GET /api/health`

JWT secret from config. Static files mounted from `tele-v-balance/` dir.

## Step 5 — Design System Options

Three supported design systems. Choose based on user's reference:

### Option A: Sport Priority style (legacy)
```css
:root {
  --color-purple: #5f498f;
  --color-red: #d62445;
  --color-gradient: linear-gradient(135deg, #5f498f, #d62445);
  --color-bg: #e4e8f1;
  --color-card: #f8fafe;
  --color-text: #101113;
  --font: 'Comfortaa', sans-serif;
  --radius: 16px;
  --shadow: 0 2px 12px rgba(0,0,0,0.08);
}
```
Use Comfortaa from Google Fonts. Cards on light blue-gray bg. Gradient headers (purple→red). Rounded corners.

### Option B: SaaS-dashboard style (Linear/Stripe/Notion inspired — preferred for CRM UIs)
```css
:root {
  --header-bg: #1A1F36;      /* Dark graphite */
  --header-height: 72px;
  --bg: #F8F9FA;              /* Near-white */
  --primary: #FF6B35;         /* Orange accent */
  --primary-hover: #e55a2b;
  --success: #00B894;
  --danger: #E74C3C;
  --warning: #FDCB6E;
  --text-primary: #222831;
  --text-secondary: #6B7280;
  --border: #E5E7EB;
  --card-radius: 16px;
  --card-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  --font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --max-width: 1600px;
  --padding-x: 32px;
}
```
Use Inter from Google Fonts. White bg, dark header, orange accent. Desktop-first, large cards, generous whitespace. Lucide icons (https://unpkg.com/lucide@latest). Layout uses header + sidebar (admin) or header + horizontal nav (client).

**Admin layout** — sidebar 260px fixed left, main content area with margin-left 260px:
```html
<aside class="sidebar">
  <div class="sidebar-logo">FitClub CRM</div>
  <nav class="sidebar-nav">
    <a href="dashboard.html">📋 Schedule</a>
    <a href="clients.html">👥 Clients</a>
    <a href="teachers.html">👨‍🏫 Teachers</a>
    <a href="settings.html">⚙️ Settings</a>
    <a href="technical.html">🔧 Technical</a>
  </nav>
  <div class="sidebar-footer"><button onclick="logout()">🚪 Logout</button></div>
</aside>
<div class="main-content">...</div>
```

**Client layout** — header with horizontal nav (light text on dark bg), page content centered:
```html
<header class="header">
  <div class="header__inner">
    <div class="header__logo">Fit<span>Club</span></div>
    <nav class="header__nav">
      <a href="dashboard.html" class="active">📅 Календарь</a>
      <a href="bookings.html">📅 Мои занятия</a>
      <a href="teachers.html">👨‍🏫 Преподаватели</a>
      <a href="about.html">ℹ️ О клубе</a>
    </nav>
  </div>
</header>
```

### Option D: Bottom-sheet layer overlay (client-facing panels)

When the user wants **slide-up layers with swipe-to-close** for sub-pages (Мои тренировки, Тренеры, О клубе) — a lighter alternative to full right panels:

**Core concept:** Single page with header. Sub-page content opens as a **slide-up sheet** from the bottom. The sheet has:
- White rounded top corners, full width, max 92vh height
- Dark overlay behind
- Grip handle at top (swipe hint)
- ← Back and ✕ Close buttons in the header
- Nested navigation (history stack: ← Back goes to previous within the sheet)
- Fetches content via `fetch(pageUrl)` → strips `<header>` and `<style>` → injects into `.layer-sheet-body`

**CSS:**
```css
.layer-overlay {
    position: fixed; inset: 0; z-index: 900;
    background: rgba(0,0,0,0.4);
    opacity: 0; visibility: hidden;
    transition: opacity 0.3s ease, visibility 0.3s;
}
.layer-overlay.active { opacity: 1; visibility: visible; }

.layer-sheet {
    position: fixed; bottom: 0; left: 0; right: 0;
    z-index: 901;
    background: var(--bg, #F8F9FA);
    border-radius: 20px 20px 0 0;
    max-height: 92vh; overflow-y: auto;
    transform: translateY(100%);
    transition: transform 0.35s cubic-bezier(0.32, 0.72, 0, 1);
    box-shadow: 0 -4px 30px rgba(0,0,0,0.12);
}
.layer-overlay.active .layer-sheet { transform: translateY(0); }

.layer-sheet-header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 16px 20px 12px; position: sticky; top: 0;
    background: var(--bg, #F8F9FA); z-index: 2;
    border-bottom: 1px solid var(--border, #E5E7EB);
}
.layer-sheet-body { padding: 20px; min-height: 200px; }
.layer-grip { width: 36px; height: 4px; border-radius: 2px;
    background: #D1D5DB; margin: 8px auto 0; cursor: grab; }
```

**JS (open/close + swipe + history):**
```javascript
var layerHistory = [];

function openLayer(page) {
  document.getElementById('layerOverlay').classList.add('active');
  layerHistory.push(page);
  // Show back button if history > 1
  // Fetch page content, strip header+style, inject into layerBody
  fetch(page)
    .then(r => r.text())
    .then(html => {
      var content = (html.match(/<body[^>]*>([\s\S]*)<\/body>/i) || [])[1] || html;
      content = content.replace(/<header[\s\S]*?<\/header>/i, '');
      content = content.replace(/<style[^>]*>[\s\S]*?<\/style>/gi, '');
      document.getElementById('layerBody').innerHTML = content;
    });
}

function closeLayer() { layerHistory = []; document.getElementById('layerOverlay').classList.remove('active'); }
function layerBack() {
  layerHistory.pop(); var prev = layerHistory[layerHistory.length - 1];
  if (prev) openLayer(prev); else closeLayer();
}

// Touch swipe to close (top 60px zone of sheet):
function initSwipe() {
  var startY = 0, currentY = 0, dragging = false;
  var sheet = document.getElementById('layerSheet');
  var overlay = document.getElementById('layerOverlay');
  overlay.addEventListener('touchstart', function(e) {
    if (e.target === overlay) return;
    var rect = sheet.getBoundingClientRect();
    if (e.touches[0].clientY - rect.top < 60) { startY = e.touches[0].clientY; dragging = true; }
  }, { passive: true });
  overlay.addEventListener('touchmove', function(e) {
    if (!dragging) return;
    currentY = e.touches[0].clientY;
    var dy = currentY - startY;
    if (dy > 0) sheet.style.transform = 'translateY(' + dy + 'px)';
  }, { passive: true });
  overlay.addEventListener('touchend', function() {
    if (!dragging) return; dragging = false;
    if (currentY - startY > 120) closeLayer();
    sheet.style.transform = '';
  }, { passive: true });
}
```

**Use when:** the user says «сделай слои как у Фёдора» or wants sub-pages to open as overlays without full navigation.

### Option C: Fedora-style slide panels (preferred for client-facing UIs)

When the user says **«как у Фёдора»** / **«как на сайте школы тенниса Эйс»** / points to `http://...:8093/start/` — use this approach:

**Core concept:** Single page with left sidebar menu. Content areas open as **slide-over panels** that overlap the page (no full-page navigation). Two panel types:

| Panel type | Direction | Size | Behaviour |
|-----------|-----------|------|-----------|
| **Right panel** (calendar, booking) | Slides from right | 85% width (desktop), 100% (mobile) | Visible layering: the edge of the underlying page stays visible. Swipe left to dismiss. |
| **Bottom sheet** (contacts, info) | Slides from bottom | Full width, max 70% height (desktop), 85% (mobile) | Drag handle at top. Swipe down to dismiss. |

**CSS implementation** — right slide panel:
```css
.panel-overlay {
    position: fixed; inset: 0; z-index: 1000;
    background: rgba(0,0,0,0.3);
    opacity: 0; visibility: hidden; transition: all 0.3s;
}
.panel-overlay.open { opacity: 1; visibility: visible; }

.panel-slide {
    position: fixed; top: 0; right: 0; bottom: 0;
    width: 85%; max-width: 520px;
    z-index: 1001;
    background: var(--card-bg);
    box-shadow: -4px 0 24px rgba(0,0,0,0.1);
    transform: translateX(100%);
    transition: transform 0.35s cubic-bezier(0.32,0.72,0,1);
    will-change: transform;
    display: flex; flex-direction: column;
}
.panel-slide.open { transform: translateX(0); }
.panel-slide.dragging { transition: none; }
```

**CSS implementation** — bottom sheet:
```css
.bottom-sheet-backdrop { /* same as .panel-overlay */ z-index: 1100; }

.bottom-sheet {
    position: fixed; left: 0; right: 0; bottom: 0;
    z-index: 1101;
    background: var(--card-bg);
    border-radius: 20px 20px 0 0;
    box-shadow: 0 -4px 24px rgba(0,0,0,0.1);
    transform: translateY(100%);
    transition: transform 0.35s cubic-bezier(0.32,0.72,0,1);
    will-change: transform;
    max-height: 70vh;
    display: flex; flex-direction: column;
}
.bottom-sheet.open { transform: translateY(0); }
.bottom-sheet.dragging { transition: none; }

.bottom-sheet-handle {
    width: 40px; height: 4px; border-radius: 2px;
    background: #D1D5DB; margin: 10px auto 4px; flex-shrink: 0;
}
```

**JS — open/close controls (globals, called from onclick):**
```javascript
function openPanel(name) {
    document.getElementById('panelOverlay').classList.add('open');
    document.getElementById('panel' + name.charAt(0).toUpperCase() + name.slice(1)).classList.add('open');
    document.body.style.overflow = 'hidden';
}
function closePanel() {
    document.querySelectorAll('.panel-slide.open').forEach(function(p) { p.classList.remove('open'); });
    document.getElementById('panelOverlay').classList.remove('open');
    document.body.style.overflow = '';
}
function openBottomSheet(id) {
    document.getElementById('bottomSheetBackdrop').classList.add('open');
    document.getElementById(id).classList.add('open');
    document.body.style.overflow = 'hidden';
}
function closeBottomSheet() {
    document.querySelectorAll('.bottom-sheet.open').forEach(function(s) { s.classList.remove('open'); });
    document.getElementById('bottomSheetBackdrop').classList.remove('open');
    document.body.style.overflow = '';
}
```

**JS — touch swipe for right panel:**
```javascript
document.querySelectorAll('.panel-slide').forEach(function(el) {
    var sx = 0, curX = 0, dr = false;
    el.addEventListener('touchstart', function(e) { sx = e.touches[0].clientX; curX = 0; dr = false; }, { passive: true });
    el.addEventListener('touchmove', function(e) {
        var dx = e.touches[0].clientX - sx;
        if (dx > 10 && Math.abs(dx) > Math.abs(e.touches[0].clientY - sx) + 5) {
            dr = true; curX = dx;
            el.style.transform = 'translateX(' + dx + 'px)';
            el.classList.add('dragging');
            var overlay = document.getElementById('panelOverlay');
            if (overlay) overlay.style.opacity = '0.6 + (1 - Math.min(1, dx / 300)) * 0.4';
        }
    }, { passive: true });
    el.addEventListener('touchend', function() {
        if (dr && curX > 80) { closePanel(); }
        el.style.transform = ''; el.classList.remove('dragging');
        var overlay = document.getElementById('panelOverlay');
        if (overlay) overlay.style.opacity = '';
        dr = false;
    }, { passive: true });
});
```

**JS — touch swipe for bottom sheet:**
```javascript
document.querySelectorAll('.bottom-sheet').forEach(function(el) {
    var sy = 0, dy = 0, sw = false;
    el.addEventListener('touchstart', function(e) { sy = e.touches[0].clientY; dy = 0; sw = false; }, { passive: true });
    el.addEventListener('touchmove', function(e) {
        dy = e.touches[0].clientY - sy;
        if (dy > 0 && el.scrollTop <= 0) {
            sw = true; el.classList.add('dragging');
            el.style.transform = 'translateY(' + dy + 'px)';
            var backdrop = document.getElementById('bottomSheetBackdrop');
            if (backdrop) backdrop.style.opacity = '0.6 + (1 - Math.min(1, dy / 300)) * 0.4';
        }
    }, { passive: true });
    el.addEventListener('touchend', function() {
        if (sw && dy > 80) { closeBottomSheet(); }
        el.style.transform = ''; el.classList.remove('dragging');
        var backdrop = document.getElementById('bottomSheetBackdrop');
        if (backdrop) backdrop.style.opacity = '';
        sw = false;
    }, { passive: true });
});
```

**Desktop layout:** 280px left sidebar with menu list + main content area on the right. The right panel overlaps the main content area at 85% width.
**Mobile layout:** Sidebar becomes a slide-out drawer (hamburger button), panels go full-width.

**Reference:** `references/fedora-slide-panels.md` — full HTML structure and live example analysis.

## Step 6 — Key pages

| Page | URL | Features |
|------|-----|----------|
| Booking | `/` | Calendar → time → equip → form → cart → submit |
| Login | `/login.html` | Phone input → code → JWT store |
| Profile | `/profile.html` | Abonement card, upcoming bookings, history |
| Admin settings | `/admin.html` | Equip CRUD, hours, passes, trial config |
| Dashboard | `/dashboard.html` | Today stats, weekly stats |
| Clients | `/admin/clients.html` | Client list, abonement assignment |
| Bookings | `/admin/bookings.html` | All bookings, mark attended, filter |

## Step 7 — Multi-booking cart with preview (index.html)

Core logic for the cart-based booking flow with abonement limit enforcement and preview step:

```javascript
let cart = []; // [{date, time, equipId, equipName}]
let userData = null; // {abonement_sessions_left, ...}

// On page load: fetch user data + abonement limits
async function loadUserData() {
  const r = await fetch('/api/auth/verify', { headers: { Authorization: 'Bearer ' + token } });
  if (r.ok) userData = (await r.json()).user;
}

function getAvailableSlots() {
  if (!userData) return Infinity; // fallback (shouldn't happen)
  const left = userData.abonement_sessions_left || 0;
  if (left > 0) {
    // Count existing future bookings
    // available = left - already_booked
    return Math.max(0, left - existingBookings);
  }
  // No sessions left → can book 1 trial
  return 1;
}

function addToCart(date, time, equipId, equipName) {
  const available = getAvailableSlots();
  if (cart.length >= available) {
    showError('Вы можете записаться не более чем на ' + available + ' занятий');
    return;
  }
  cart.push({ date, time, equipId, equipName });
  updateCartUI();
}

function updateCartUI() {
  const available = getAvailableSlots();
  // Show floating cart bar: "Выбрано N из M доступных"
  document.getElementById('cart-bar').classList.toggle('show', cart.length > 0);
  // Render items with remove button
}

async function showPreview() {
  // Show modal with full list of selected slots
  // "Вы собираетесь записаться:"
  //   12 марта 10:00 — Качель №1
  //   12 марта 11:00 — Качель №2
  // [Подтвердить] [Отмена]
  // On confirm → submitAll()
}

async function submitAll() {
  // For each slot, POST /api/book — if any slot is occupied, abort all
  // Show success screen with booked slots list
}
```

The cart bar is a fixed-position bottom panel with:
- Count badge: «Выбрано N из M доступных»
- List of selected slots (date+time+equip) with X to remove
- CTA button «Записаться на N занятий» → opens preview modal
- Preview modal lists all slots → «Подтвердить» / «Отмена» buttons

**Abonement limit in cart:**
- If `sessions_left > 0`: show «Осталось N занятий. Можно выбрать до N слотов.»
- If `sessions_left = 0`: show «У вас 0 оплаченных занятий. Вы можете записаться на 1 занятие и оплатить при приходе.»
- Cart add is blocked if `cart.length >= getAvailableSlots()`

## Step 8 — Single-URL architecture (phone-based routing)

**Core concept:** ONE URL, ZERO separate pages for different roles. The app routes based on the phone number entered:

| Phone number entered | Route | What happens |
|---|---|---|
| **8 восьмёрок (88888888)** | → Admin panel | Full access: settings, calendar, clients |
| **New phone (not in DB)** | → Registration | Asks for name → creates user → client cabinet |
| **Existing phone (in DB)** | → Client cabinet | Shows abonement, calendar, history |
| **Admin code in settings** (configurable, default "9999" or "88888888") | → Admin panel | Same as above |

**Implementation pattern:**

```python
# server.py — single-entry auth endpoint
@app.post("/api/auth/login")
async def login(data: LoginRequest):
    if data.phone in settings.get("admin_phones", ["88888888"]):
        # → admin mode
        return {"role": "admin", "token": admin_jwt, "redirect": "/admin.html"}
    
    user = db.execute("SELECT * FROM users WHERE phone=?", (data.phone,)).fetchone()
    if user:
        # → returning client
        return {"role": "client", "token": user_jwt, "redirect": "/", "user": dict(user)}
    
    # → new client (show registration form)
    return {"role": "new", "message": "Введите имя для регистрации"}
    
@app.post("/api/auth/register")
async def register(data: RegisterRequest):
    # Create user → return token → redirect to client cabinet
    ...
```

**Frontend (index.html):** Shows only a phone input field on load. After phone submission:
- `needs_register=true` → shows name input + «Зарегистрироваться»
- `role=admin` → redirects to `#/admin` (admin panel SPA)
- `role=client` → shows client cabinet with tabs

**Key principle:** The user sees EXACTLY ONE URL. The page content changes based on who logs in. No complex routing, no separate login pages — just a phone input.

Also note: when the user says «ссылки не работают», first check if the server process is actually alive (the most common cause is a stopped process, not a misconfigured nginx).

**Reference:** See `references/bodybalance-tom-spec-reference.md` for a complete multi-volume spec example from the «Тело в балансе» project (July 2026).

## Step 8 — Auth flow (legacy approach)

Phone-only auth (NO SMS codes, NO passwords). Admin enters via special code.

### Client flows: (legacy — see Step 14 for v3 password-based approach)

**Flow A — New client (first visit):**
1. User opens site → sees phone input + name input + "Войти" button
2. User enters phone + name → POST `/api/auth/register`
3. Server creates user in DB, returns JWT + user data
4. Token saved to localStorage, redirect to `/` (booking calendar page)

**Flow B — Returning client:**
1. User opens site → sees phone input
2. User enters phone → POST `/api/auth/login`
3. Server checks DB: if found → returns `{exists:true, token, user, redirect: "/"}`
4. Token saved to localStorage, redirect to `/` with greeting bar "Имя, ваш личный кабинет"
5. If not found → returns `{exists:false}` → show name input, proceed as Flow A

**Flow C — Admin login:**
1. User clicks "Вход для администратора" link on login page
2. Admin enters special code → POST `/api/auth/admin-login`
3. Server checks against settings `admin_password` (default "9999")
4. Returns admin JWT + redirect to `/admin.html`

**Token handling:**
- `localStorage.setItem('auth_token', token)`
- On each page load, check localStorage for token. If found, GET `/api/auth/verify` → pre-fill user data or redirect to login on 401
- **Login page guard**: If token exists and valid → redirect to `/` immediately
- **Profile page guard**: If no token or 401 → redirect to `/login.html`
- **Preview bypass**: Add `?preview` to skip auth check for visual QA without a token: `if (!isLoggedIn() && !location.search.includes('preview')) redirect`. Keep production check intact — `?preview` is a dev/debug flag, never a default.
- **Admin page guard**: If no token or not admin → redirect to `/login.html`
- **Logout**: Clear localStorage and redirect to login

## Step 9 — Abonement model

Two tables for abonement tracking: current state (on users) + history (separate table).

```sql
-- Users table carries CURRENT abonement state directly:
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    phone TEXT UNIQUE NOT NULL,
    name TEXT DEFAULT '',
    created_at TEXT DEFAULT (datetime('now')),
    abonement_type TEXT DEFAULT '',      -- 'trial' | 'basic' | 'unlimited' | ''
    abonement_sessions_total INTEGER DEFAULT 0,
    abonement_sessions_left INTEGER DEFAULT 0,
    abonement_start TEXT,
    abonement_end TEXT
);

-- Abonement history — every abonement ever assigned, including expired ones.
-- This is what the admin sees in the client card under "История абонементов".
CREATE TABLE abonement_history (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    abonement_type TEXT NOT NULL,
    sessions_total INTEGER NOT NULL,
    sessions_used INTEGER DEFAULT 0,
    start_date TEXT NOT NULL,
    end_date TEXT,
    status TEXT DEFAULT 'active',        -- active / expired / cancelled
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Session log tracks actual attendance:
CREATE TABLE session_log (
    id TEXT PRIMARY KEY,
    user_id TEXT, booking_id TEXT,
    date TEXT NOT NULL, time TEXT NOT NULL,
    equip_name TEXT DEFAULT '',
    attended INTEGER DEFAULT 1
);
```

**When admin assigns abonement:**
1. Update user's `abonement_type`, `sessions_total`, `sessions_left`, `abonement_start`, `abonement_end`
2. Insert into `abonement_history`

**When admin expires/completes an abonement:** Set `status='expired'` in `abonement_history`.

**Admin assigns abonement**: POST `/api/abonement/assign` with `{user_id, type, sessions_count}` → sets abonement_type + sessions_total = sessions_left = sessions_count.

**Limit logic (CRITICAL for UX)**:
- `max_future_bookings = sessions_left` — client can have at most `sessions_left` future bookings
- When booking: `already_booked = count of confirmed bookings for this user_id`
- `available_to_book = sessions_left - already_booked`
- If `available_to_book <= 0` → block with message: «У вас 0 оплаченных занятий. Вы можете забронировать 1 занятие и оплатить по факту прихода.»
- If `sessions_left = 0` (no abonement or exhausted): client can book **1** trial slot (no abonement deduction, marked `is_trial=1`)
- Client can distribute all available sessions across different days in one go (multi-booking cart with limit enforcement)

**Spending a session**: On "mark visited" (PUT `/api/bookings/{id}/status` with status="visited"):
1. Insert row into session_log (user_id, booking_id, date, time)
2. UPDATE users SET abonement_sessions_left = MAX(0, abonement_sessions_left - 1)

**Profile shows**: 
- Abonement type, progress bar (`sessions_left / sessions_total`)
- If `sessions_left = 0` and `sessions_total > 0`: «У вас 0 оплаченных занятий. Вы можете забронировать дату следующего занятия и произвести оплату по факту прихода.»
- If `sessions_total = 0`: «У вас нет абонемента. Приобретите в клубе.»
- Upcoming bookings with cancel button
- History from session_log (visited dates, times, equipment)

Timeweb blocks all ports except 80 from outside. Solution: nginx reverse proxy:

```nginx
location /booking/ {
    proxy_pass http://CONTAINER_IP:8110/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    # ... standard proxy headers
}
```

Get container IP with `hostname -I` (typically 172.17.0.x). Edit nginx on the HOST via SSH.

**Pitfall**: Container's `127.0.0.1` ≠ host's `127.0.0.1`. Use Docker bridge IP.

## Step 10 — Client import/export (admin)
GET /api/admin/export-clients
```
Returns CSV with columns: `phone,name,abonement_type,sessions_total,sessions_left,created_at`

### Import clients from CSV
```
POST /api/admin/import-clients  (multipart/form-data: file=clients.csv)
```
CSV format (phone + name only, no abonements):
```
phone,name
+79316303020,Иван Иванов
+79111234567,Мария Петрова
```
- Rows with existing phone numbers are **skipped** (logged to import_log table)
- New rows create users with phone + name (no abonement — admin assigns manually later)
- Admin can then assign abonements in the clients panel

## Recovery — Server died / process disappeared


When a previously-working booking system returns 502 and no process is found:

```bash
# 0. First, identify which python has the required packages
#    (system python3 at /usr/bin/python3 may NOT have jwt/uvicorn)
#    Check Hermes venv or try `uv pip install` first
which python3
python3 -c "import jwt" 2>&1 || python3 -c "import sys; sys.path.insert(0, '/opt/hermes/.venv/lib/python3.13/site-packages'); import jwt" 2>&1

# 1. Install missing deps if needed (use Hermes venv)
uv pip install pyjwt fastapi uvicorn 2>&1

# 2. Check if files still exist
ls -la /opt/data/builder/server.py /opt/data/builder/booking.db

# 3. If nothing found, restart the server using the CORRECT python (with venv pkgs)
cd /opt/data/builder && /opt/hermes/.venv/bin/python3 server.py &
echo "Started, PID: $!"

# 4. Verify
sleep 2
curl -s http://localhost:8110/api/health
curl -s http://91.132.57.16/booking/ | head -5
```

**Common causes of server death:**
- Disk full → SQLite crashes (check `df -h`)
- OOM killer (check `dmesg | grep -i oom`)
- Server container restart (Docker/s6 restart kills children)
- `reload=True` in uvicorn with syntax error in hot-reloaded file
- python3 vs venv mismatch (system python3 lacks pyjwt/fastapi/uvicorn)
- Health endpoint path mismatch (old watcher checks /api/health, new API is /api/v1/health)

### Auto-restart via cron watcher (preferred over nohup)

For reliability, set up a cron watcher that checks every 5 minutes and restarts the server.

**⚠️ Check for duplicate watchers first!** Before creating a new watcher for a port, list existing cron jobs (`cronjob action='list'`) and confirm no other watcher already monitors the same port. This session had TWO cron jobs (Booking Server Watcher + FitClub Server Watcher) both checking port 8110 — one was a no_agent script, the other was an LLM-driven job that produced noisy "all healthy" messages to the chat. Duplicate watchers lead to redundant load and chat spam.

**Deliver mode:** For silent operation, set `deliver: "local"` on the cron job so it runs quietly without sending status messages to the chat. Only deliver to `origin` when the user explicitly wants notifications. When correcting an existing noisy watcher, update its deliver field rather than deleting it. The user's preference: **«не шуми в топик»** — don't spam the chat with routine "all healthy" messages. Only alert on actual failures.

**Step A — Create watcher script** at `~/.hermes/scripts/booking-watch.sh`:
```bash
#!/bin/bash
if ! curl -sf http://localhost:8110/api/health > /dev/null 2>&1; then
    cd /opt/data/builder || exit 1
    pkill -f "server.py" 2>/dev/null
    sleep 1
    /opt/hermes/.venv/bin/python3 server.py > /opt/data/logs/booking-server.log 2>&1 &
    echo "Booking server restarted at $(date)" >> /opt/data/logs/booking-watch.log
fi
```

**Step B — Create no_agent cron job** (schedule `*/5 * * * *`, no_agent=true, script=`booking-watch.sh`). The watcher runs every 5 minutes and restarts the server if it's unresponsive. This also covers container restarts (worst case: 5 min downtime).

**Trust but verify with nginx:**
When checking if /booking/ works, the nginx proxy is on the HOST (not in Docker). From inside the container, curl localhost:8110 to test the server, then curl 91.132.57.16/booking/ to test the proxy. If proxy returns 502 but server is healthy → check nginx config on host via SSH. The container's IP (get via `hostname -I`, typically 172.17.0.x) is what nginx must proxy to.

## Session context gotcha (multi-topic threads)

When a user asks **«вспомни контекст этой сессии» / «чем тут занимались»** and there are multiple active project threads:

1. **Don't jump to broad keyword search** — searching by project name alone may return results from a DIFFERENT thread that happens to have similar keywords
2. **First identify the current thread/chat**: the topic number or chat_id in the delivery context
3. **Search for that thread_id in sessions** — if a session was recently cleaned/reset, the thread may be starting fresh with no prior context
4. **Only if the thread-specific search yields nothing**, fall back to broader searches and acknowledge the uncertainty

This avoids the mistake of answering with context from another thread (e.g. replying with tennis school details when the user asked about the booking system in a different topic).

## Post-build: nginx prefix redirect audit (REQUIRED after any build)

After deploying behind nginx with a path prefix (e.g., `/booking/` → `localhost:8110`), redirect paths in ALL frontend pages must use the full external URL. The server serves files at `/admin/dashboard.html` but the browser sees them at `/booking/admin/dashboard.html`.

**Audit all redirects — batch fix pattern:**
```bash
cd /opt/data/builder/tele-v-balance
```bash
# Fix 1: root redirects (wrong without nginx prefix)
find admin/ client/ -name "*.html" -exec sed -i \
  "s|window.location.href = '/'|window.location.href = '/booking/'|g" {} +

# Fix 2: role-based redirects (admin -> client pages)
find client/ -name "*.html" -exec sed -i \
  "s|window.location.href = '/admin/dashboard.html'|window.location.href = '/booking/admin/dashboard.html'|g" {} +

# Fix 3: same for index.html / root-level pages
sed -i "s|window.location.href = '/'|window.location.href = '/booking/'|g" *.html 2>/dev/null

# Verify nothing was missed:
grep -rn "window.location.href = '/'" admin/ client/ *.html 2>/dev/null \
  | grep -v "/booking/" || echo "All clean"
grep -rn "window.location.href = '/admin/" client/ 2>/dev/null \
  | grep -v "/booking/" || echo "All clean"
```
  | grep -v "/booking/" || echo "All clean"
```

**Common offenders (always check):**
- `admin/dashboard.html` line ~126: redirects to `/` on auth failure → must be `/booking/`
- `client/dashboard.html` and all `client/*.html` files: same pattern
- `index.html` inline login JS: after successful auth, `redirectToCabinet()` in `app.js` uses `/booking/` prefix, but inline `login.html` / legacy pages may have hardcoded `/`

## Post-build: verify auth headers in all fetch() calls

After subagent code is merged, scan all client pages for direct `fetch()` calls that may lack the Authorization header:
```bash
cd /opt/data/builder/tele-v-balance
grep -rn "fetch(API_BASE" admin/ client/ *.html 2>/dev/null | grep -v app.js
```
Every `fetch()` call should use `apiGet()` or `apiPost()` from `app.js` (which adds the `Authorization: Bearer` header), OR include `headers: apiHeaders()` explicitly.

## Post-build: static file size sanity check

A quick way to detect a broken catch-all route (all requests returning index.html):
```bash
# All responses should have DIFFERENT sizes for different files
curl -s -o /dev/null -w '%{http_code} %{size_download}bytes' http://localhost:8110/style.css
curl -s -o /dev/null -w ' %{http_code} %{size_download}bytes' http://localhost:8110/app.js
curl -s -o /dev/null -w ' %{http_code} %{size_download}bytes' http://localhost:8110/admin/dashboard.html
echo "  ← all different sizes = OK, all same = catch-all bug"
```

## Post-build: verify loading states on all admin/client pages

Every page with a loading spinner must hide it in BOTH the success path AND the error path. The most common bug: `catch(err)` shows a toast but leaves the spinner visible, making the page look frozen.

See `references/loading-state-never-hidden.md` for the exact bug pattern, fix, and detection command.

## Post-build: diagnose port conflicts

When the server reports "Address already in use" but no python process is visible, see `references/port-conflict-debugging.md` for the diagnosis flowchart.

## Debugging: password hash mismatch

When login returns `INVALID_PASSWORD` with a known-correct password:
```python
import hashlib, sqlite3

# 1. Get the stored hash
conn = sqlite3.connect('booking.db')
row = conn.execute("SELECT password_hash FROM users WHERE phone=?", (phone,)).fetchone()
stored_hash = row[0]
conn.close()

# 2. Manually verify with the app's hash function
salt, expected = stored_hash.split("$", 1)  # server uses $ separator
h = hashlib.sha256((salt + known_password).encode()).hexdigest()
print(f"Mismatch!" if h != expected else f"Matches!")

# 3. If mismatch: the hash was created with a DIFFERENT algorithm.
#    Common cause: creating users from CLI using pbkdf2_hmac instead of sha256+salt.
#    Fix: re-create hash using the server's _hash_password() function.
```

## Pitfalls

- **Disk space**: Check `df -h` before installing packages. 100% full = everything breaks. Clean with server-cleanup skill. Biggest space hogs: uv cache (`~/.cache/uv/`), git objects (`.git/objects/pack/`), old backups. Run `du -sh /opt/data/*/ | sort -rh | head -10` first.
- **pip/uv install blocked**: Terminal tool may reject `pip install` as "long-running process". Run as background process (`background=true, notify_on_complete=true`) and wait for it.
- **FastAPI static files**: Mount at `/` with `StaticFiles(directory="tele-v-balance/", html=True)`. Trailing slash matters. All HTML files use relative paths (e.g. `style.css`) — works because they're served from the same directory.
- **Nginx on Timeweb**: Port 8110+ is blocked externally. Solution: SSH to host and add proxy location in `/etc/nginx/sites-enabled/default`. Container's `127.0.0.1` ≠ host's — use Docker bridge IP (`172.17.0.x`, get via `hostname -I`). Always verify with `nginx -t && nginx -s reload`.
- **Container without published ports**: If the container has no `-p HOST_PORT:CONTAINER_PORT` mapping, the service is unreachable externally even though it works on `localhost`. Hotfix via iptables on Docker host (see `references/docker-port-expose-from-container.md`). Needs SSH root access to the host.
- **XAPK ≠ APK**: XAPK is a ZIP containing APK + config splits + manifest.json. Extract with Python zipfile, find `com.*.app.apk`, then analyze that file.
- **Minified JS**: Ionic/Angular bundle's main JS is minified (one file, ~3MB). Regex extraction works but misses context. Focus on: route paths (`path: "..."`), API URLs (search for `https://api.`), CSS variable patterns (`--color-*`), font names.
- **«***» artifacts in subagent code**: Subagents write `str *** Header(None, alias="Authorization")`
- **`backdrop-filter: blur()` + sticky header = page flicker**: When `backdrop-filter: blur()` (or `-webkit-backdrop-filter`) is applied to a `position: sticky` element (e.g., `.main-header`), many browsers (Chrome, Firefox) cause the entire page to flash/flicker on scroll or content re-render, especially on certain GPUs. **Fix:**
  1. Remove `backdrop-filter` from the sticky element — use a solid background instead (`background: #FFFFFF`)
  2. If partial transparency is desired, use a fully opaque fallback and skip the blur effect
  3. Add GPU compositing hints: `will-change: transform` and `transform: translateZ(0)` to force the browser to composite on the GPU layer
  4. Background color `rgba(255,255,255,0.85)` → solid `#FFFFFF` is visually similar and prevents flicker
  This issue was found on the admin dashboard of the booking CRM and fixed by replacing the translucent+blur header with a solid white header. instead of `str = Header(None, alias="Authorization")`. They also drop `def` keywords from function definitions, leaving only `authorization: str *** ` as orphaned lines. And they write `auth: str = Header("")` which FastAPI treats as an `Auth:` header (not `Authorization:`). **Fix sequence after receiving subagent output:**
  1. Global replace `str *** ` → `str = ` (with trailing space)
  2. Global replace `auth: str = Header("")` → `authorization: str *** Header(None, alias="Authorization")` (then re-run step 1)
  3. Check for orphaned `authorization: str = Header(...)` lines that lost their `async def <func>(` prefix — these need the function name restored based on the route path
  4. Run `python3 -c "import py_compile; py_compile.compile('server.py', doraise=True)"` to verify
  5. If syntax error persists, check the exact error line — it's often an unclosed parenthesis in a multi-line function signature (missing `):`)
- **read_file line numbers**: `read_file` output prepends line numbers (`1|...`). DO NOT feed this content back into `write_file` — the line numbers will be written into the file and break it. Always use `terminal` with a heredoc or a clean string in `execute_code` to write Python files.
- **Telegram links**: Send URLs as bare text without markdown formatting. Telegram auto-detects links. If wrapped in backticks or extra text, they become non-clickable. Plain `http://domain/path` works.
- **Cron script path**: Cron jobs with `no_agent=true` + `script=` require the script to be in `~/.hermes/scripts/`. Absolute paths like `/opt/data/scripts/something.sh` are rejected. Copy or symlink into `~/.hermes/scripts/`.
- **Mass sed breaks JS variable names**: When rebranding (e.g., "FitClub" → "Тело в балансе") or localizing UI labels (e.g., "Teachers" → "Тренеры"), `sed -i 's/Teachers/Тренеры/g' admin/*.html` will also replace ALL occurrences inside JavaScript identifiers: `allTeachers` → `allТренеры`, `loadTeachers()` → `loadТренеры()`, `renderTeachers()` → `renderТренеры()`. These cause silent ReferenceErrors at runtime. **Always**:
  1. First run `grep -rn "TargetWord" --include="*.html" --include="*.js" --include="*.css"` and classify each match type (UI text vs JS code vs CSS vs file paths)
  2. Scope sed to HTML-text-only: `sed -i 's/>OldName</>НовоеИмя</g'` instead of bare string replacement
  3. Never let sed touch JS variable names, function names, CSS class selectors, or element IDs
  4. After any mass replacement, verify with `grep -rn '[a-z]РусскоеСлово'` to catch broken JS identifiers
  5. See `references/safe-text-replacement.md` for the full safe workflow

- **Full localization of an existing app — systematic find-and-replace pattern**: When a user reports «не все пункты меню переведены», do NOT fix one file at a time. The problem is always systemic: subagents generated some pages with English display strings, and they're scattered across ALL HTML files. Use this batch workflow:
  1. **Scan all HTML/JS files for English display strings** using targeted grep patterns:
     ```bash
     cd /opt/data/builder/tele-v-balance
     grep -rn '\b(Save|Edit|Cancel|Profile|Delete|Close|Confirm|Search|Active|Fired|Name|Phone|Status|Description|Error:|Admin)\b' \
       --include="*.html" --include="*.js" | grep -v 'console\.\|\.js:' | grep -v '\.css:' | grep -v node_modules
     ```
  2. **Classify each match as UI text or JS code** — the same word may appear in both contexts (e.g., `Save` = button label, `saveProfile` = function name)
  3. **Fix each file systematically** using `patch()` (not `sed`!) for safety:
     - Find all English strings in template literals (`'Save'`, `'Cancel'`, `'Active'`)
     - Fix one file at a time, testing with `read_file` after each patch to verify
     - Pay special attention to: modal button labels, toast messages, table column headers, placeholder texts, JS alert/confirm strings
  4. **Re-scan after all fixes** to catch any remaining English:
     ```bash
     grep -rn "'[A-Z][a-z]" --include="*.html" admin/ client/  # finds strings starting with capital letter in single quotes
     ```
  5. **Common missed spots** (found in this project):
     - `showToast('English string', 'success')` — toast messages inside JS
     - `confirm('English text?')` — confirmation dialogs
     - Template literals with HTML: `'<h3>✏️ Edit Profile</h3>'` — modal titles
     - `placeholder="English text..."` — input placeholders
     - `document.getElementById('headerInfo').textContent = 'Admin'` — hardcoded English in init functions
     - `months = ['January', ...]`, `dayNames = ['Sun', ...]` — calendar date headers
     - Object key labels in select options: `p.sessions + ' ses, '`
     - Status labels: `statusLbl = t.is_active !== false ? 'Active' : 'Fired'`
     - `Error:` prefix in error messages
     - Loading state text: `<p>Loading client data...</p>`
  6. **Translation key convention**: Use only Russian for ALL user-facing strings. No translation functions, no i18n library. This is a single-language Russian product.
- **Spec-first, not code-first**: This user (Андрей) will correct you if you jump to code without a written specification first. Write multi-volume spec as `docs/tomN-*.md` with all flows, pages, API, DB schema, and business logic. Present for critique. Only then code. Ignoring this causes «постоянные переработки» (endless rework).
- **Python venv mismatch inside Hermes Docker container**: The system `python3` at `/usr/bin/python3` uses `/opt/data/home/.local/lib/python3.13/site-packages` and does NOT have `pyjwt`, `fastapi`, or `uvicorn`. These are only in `/opt/hermes/.venv/`. **Always verify before debugging:**
  1. `python3 -c "import jwt"` — if fails, try `/opt/hermes/.venv/bin/python3 -c "import jwt"`
  2. `uv pip show pyjwt` — checks if Hermes venv has the package
  3. If missing: `uv pip install pyjwt fastapi uvicorn`
  4. **Always launch server with:** `/opt/hermes/.venv/bin/python3 server.py` (NOT `python3 server.py`)
  5. **If `terminal(background=true)` fails to start the server** (it crashes silently with `ModuleNotFoundError` because the background shell uses system python), use `execute_code` with `subprocess.Popen` instead — it runs in the same Hermes venv as the agent:
  ```python
  import subprocess, time, os, urllib.request
  proc = subprocess.Popen(
      ['/opt/hermes/.venv/bin/python3', '/opt/data/builder/server.py'],
      cwd='/opt/data/builder', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
      preexec_fn=os.setsid)
  print(f"Server started PID: {proc.pid}")
  time.sleep(3)
  r = urllib.request.urlopen('http://localhost:8110/api/v1/health', timeout=5)
  print(f"Health: {r.status}")
  ```
  Then save the PID to a file so the cron watcher can track it.

- **_respond_error must return JSONResponse, not raise HTTPException**: FastAPI wraps HTTPException `detail=` in an extra `{"detail": {...}}` wrapper. The frontend checks `json.success` but finds `undefined` (it is at `json.detail.success`). This causes silent failures — user sees only the generic fallback message. **Fix:**
  ```python
  from fastapi.responses import JSONResponse

  # WRONG — wraps in {"detail": {...}}
  def _respond_error(code: str, message: str, status_code: int = 400):
      raise HTTPException(status_code=status_code,
          detail={"success": False, "error": {"code": code, "message": message}})

  # CORRECT — flat structure, frontend can parse
  def _respond_error(code: str, message: str, status_code: int = 400):
      return JSONResponse(status_code=status_code,
          content={"success": False, "error": {"code": code, "message": message}})
  ```
  **CRITICAL**: After switching from `raise` to `return`, ALL call sites MUST `return _respond_error(...)` instead of bare `_respond_error(...)`. A bare call returns the response object but does NOT stop execution — the function continues to the next line. Add `return ` before every call (search `grep -n '_respond_error(' server.py`, exclude the `def`).

- **_admin_required / _client_required also use HTTPException**: Same `{"detail": {...}}` wrapper issue. Change them from `raise HTTPException(...)` to `return _respond_error(...)`.

- **Stats endpoint field naming mismatch**: Subagent backends return nested fields (`today.bookings`) while subagent frontends expect flat fields (`today_bookings`). **Fix:** Define exact field names in the API spec (Tom 2), then verify frontend JS and backend Python use identical keys before declaring done. Generate a cross-reference table during code review.

- **Client calendar double auth line**: Subagents sometimes write both a function-signature `authorization:` parameter AND a standalone `authorization: str = Header(...)` inside the function body. This is visible as two identical-looking authorization lines in the same function. Fix: remove the inner (function-body) version — the signature already receives the header value.

- **Phone input validation blocks admin code shortcut**: When implementing the direct `9999` pattern, the phone input has `phoneNextBtn.disabled = val.length < 10` — this blocks 4-digit codes. Fix: `val.length < 10 && val !== '9999'`. Also put the `digits === '9999'` intercept BEFORE the `digits.length < 10` length check in the click handler, or the admin shortcut never fires.

- **Phone mask `+7` prefix corrupts short phone numbers**: The phone mask always prepends `+7` to the formatted value (e.g., `9214089` → `+7 (921) 408-9` → cleaned to `79214089`). If `_normalize_phone()` only strips leading 7 from 11-digit phones, the corrupted 8-digit variant (`79214089`) is sent to the server and won't match the DB entry (`9214089`). **Fix:** Strip leading 7/8 from ALL phones unconditionally, not just 11-digit ones:
  ```python
  def _normalize_phone(phone: str) -> str:
      digits = re.sub(r'\D', '', phone)
      if digits.startswith(('7', '8')):
          digits = digits[1:]
      return digits
  ```
  Apply the SAME normalization on the frontend before sending:
  ```javascript
  let phone = input.value.replace(/\D/g, '');
  if (phone.startsWith('7') || phone.startsWith('8')) {
      phone = phone.substring(1);
  }
  ```
  Without this fix, clients with 7-digit phones (e.g., `9214089`) can never log in through the browser, even though the API works with curl using the raw digits. Director phones stored with leading 7 (`79991112233` → normalized to `9991112233`) must also be updated in the DB to match.

- **API_BASE must include nginx sub-path when proxied**: If nginx proxies `location /booking/ { proxy_pass http://backend:8110; }`, the browser accesses files at `/booking/admin/dashboard.html` but JavaScript `fetch('/api/v1/auth/login')` resolves to the root (`91.132.57.16/api/v1/...`) which is NOT proxied to the backend. The API returns 404 even though `localhost:8110/api/v1/...` works fine. **Fix:** Either change the frontend `API_BASE` to include the sub-path, or configure nginx to also proxy `/api/` to the backend:
  ```javascript
  const API_BASE = '/booking/api/v1';  // NOT '/api/v1'
  ```
  **Detection:** Run `curl http://PUBLIC_IP/api/v1/auth/status` (should be 200) vs `curl http://PUBLIC_IP/booking/ | head` (should show content). If /api/ returns 404 but /booking/ works, the proxy only forwards the sub-path. The `/booking/` prefix must be added to all JS `API_BASE` values and route references.
  
  **Concrete batch fix:** See `references/api-base-nginx-prefix-scan.md` for exact detection commands and sed fix patterns for all file types (client pages, admin/bookings.html, admin.js, login.html, profile.html).

- **Client pages define their OWN local API_BASE — fixing `app.js` is NOT enough**: In this booking CRM architecture, the admin pages (in `/admin/`) all load `../app.js` which provides the shared `API_BASE`. But client pages (in `/client/`) each define `const API_BASE = ...` INLINE in their own `<script>` tag, overriding the shared value. This means:
  • Fixing `API_BASE` in `app.js` only fixes admin pages and `index.html`
  • ALL 8+ client pages must be fixed individually
  • After any nginx prefix change, scan for LOCAL `API_BASE` definitions, not just the shared one
  **Detection:**
  ```bash
  # Find all pages with local API_BASE that might lack the nginx prefix
  grep -rn "const API_BASE = '/api" client/ --include="*.html"
  ```
  **Fix batch pattern:**
  ```bash
  # Fix all client pages at once (replace '/api/v1' with '/booking/api/v1')
  sed -i "s|const API_BASE = '/api/v1'|const API_BASE = '/booking/api/v1'|g" \
    client/dashboard.html client/bookings.html client/booking.html \
    client/abonement.html client/buy.html client/contacts.html \
    client/teachers.html client/about.html
  
  # Also check admin pages that may have custom definitions
  grep -rn "const API_BASE" admin/ --include="*.html"
  # Common outlier: admin/bookings.html may have a different pattern entirely
  ```
  **Special case — old-style API_BASE with window.location.pathname:**
  Some pages may use `const API_BASE = (window.location.pathname.startsWith('/booking') ? '/booking' : '') + '/api';` (or without `/v1`). Replace with the flat path:
  ```bash
  # Fix window.location.pathname pattern
  grep -rn "window.location.pathname.*API_BASE" --include="*.html" --include="*.js" . | \
    grep -v node_modules | grep -v ".git"
  ```
  Then replace with `/booking/api/v1`.

- **Lucide CDN makes tab-bar navigation invisible when offline**: Using `<a href="..." data-lucide="calendar"></a>` (Lucide icons via `https://unpkg.com/lucide@latest`) with no text content means the tabs are completely invisible if the CDN fails to load. User reports "вкладки не работают" but the links are fine — they just have no visible content. **Fix:** Replace `data-lucide` attributes with emoji characters. Remove the `<script src="https://unpkg.com/lucide@latest">` import and the `setTimeout(function() { lucide.createIcons(); }, 100)` call from every page. Patch all pages at once via execute_code if there are many (4-8 pages). Example replacement:

```javascript
// BEFORE (invisible when CDN fails):
<a href="settings.html" class="tab-item" data-lucide="settings"></a>

// AFTER (always visible):
<a href="settings.html" class="tab-item">⚙️</a>
```

This is especially important because CDN loading can silently fail on mobile connections, behind corporate firewalls, or in regions with restricted internet access. Tab bars are primary navigation — they must not depend on external resources.

- **Dedicated admin login button** (alternative to 9999 shortcut): Some users find the phone + code flow confusing, especially when there's a "+7" prefix displayed. Add a dedicated «🔑 Вход для администратора» button on the login page that calls `/auth/login` with `{phone: '88888888', code: '9999'}` directly:

```html
<!-- In index.html, after the "Далее →" button: -->
<button class="btn btn-admin-link" id="adminQuickBtn">🔑 Вход для администратора</button>
```

```css
.btn-admin-link {
  display: block; width: 100%; margin-top: 16px; padding: 12px;
  background: transparent; color: #8e8e93;
  border: 1px dashed #8e8e93; border-radius: 12px;
  font-size: 0.9rem; cursor: pointer;
  transition: all 0.2s;
}
.btn-admin-link:hover { color: #5f498f; border-color: #5f498f; }
```

```javascript
// On DOMContentLoaded:
const adminQuickBtn = document.getElementById('adminQuickBtn');
adminQuickBtn.addEventListener('click', async function() {
  adminQuickBtn.disabled = true;
  adminQuickBtn.textContent = 'Вход...';
  try {
    const loginData = await apiPost('/auth/login', { phone: '88888888', code: '9999' });
    localStorage.setItem(LS_TOKEN, loginData.token);
    localStorage.setItem(LS_PHONE, '88888888');
    localStorage.setItem(LS_ROLE, 'admin');
    localStorage.setItem(LS_NAME, 'Администратор');
    redirectToCabinet();
  } catch (err) {
    adminQuickBtn.disabled = false;
    adminQuickBtn.textContent = '🔑 Вход для администратора';
    phoneError.textContent = err.message || 'Ошибка входа';
    phoneError.style.display = 'block';
  }
});
```

This button approach eliminates all confusion about the `+7` prefix, phone field validation, and Enter key handling. Keep both the 9999-typing shortcut AND the button — different users prefer different entry points.

## Step 14 — v3 Auth & Roles (password-based, three-role system)

For a **complete rewrite** with proper role separation, use this architecture.

### Database schema (v3 — replaces the v2 schema)

```sql
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    phone TEXT UNIQUE NOT NULL,
    name TEXT DEFAULT '',
    password_hash TEXT NOT NULL DEFAULT '',
    role TEXT NOT NULL DEFAULT 'client',   -- 'client' | 'admin' | 'director'
    is_active INTEGER DEFAULT 1,
    birthday TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE bookings (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    equip_id TEXT DEFAULT '',
    equip_name TEXT DEFAULT '',
    status TEXT DEFAULT 'confirmed',
    is_trial INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE abonement_history (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    abonement_type TEXT NOT NULL,
    sessions_total INTEGER NOT NULL,
    sessions_used INTEGER DEFAULT 0,
    start_date TEXT NOT NULL,
    end_date TEXT,
    status TEXT DEFAULT 'active',
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE teacher_profiles (
    user_id TEXT PRIMARY KEY,
    photo_url TEXT DEFAULT '',
    description TEXT DEFAULT '',
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE shifts (
    id TEXT PRIMARY KEY,
    admin_id TEXT NOT NULL,
    date TEXT NOT NULL,
    time_start TEXT NOT NULL,
    time_end TEXT NOT NULL,
    FOREIGN KEY (admin_id) REFERENCES users(id)
);

CREATE TABLE login_attempts (
    ip TEXT NOT NULL,
    attempt_time TEXT DEFAULT (datetime('now'))
);
```

### Pitfall: `currentUserId` из LS_USER — JSON, не строка

`localStorage.getItem(LS_USER)` возвращает JSON-строку (`'{"id":"...","name":"..."}'`), а не ID.
Если присвоить `const currentUserId = localStorage.getItem(LS_USER)`, то currentUserId станет всей JSON-строкой.
Сравнение `String(t.id) === currentUserId` никогда не совпадёт.

**Fix:**
```javascript
let currentUserId = '';
try {
    const u = JSON.parse(localStorage.getItem(LS_USER) || '{}');
    currentUserId = u.id || '';
} catch(e) {
    currentUserId = '';
}
```

Этот баг проявляется на страницах technical.html и teachers.html, где currentUserId используется для определения, может ли пользователь редактировать самого себя.

### Pitfall: `isDirector()` must check `is_owner` localStorage, not role

**Problem:** The server creates director users with `role='admin'` and `is_owner=true` in the JWT token. The frontend `isDirector()` function originally checked `localStorage.getItem(LS_ROLE) === 'director'` — which NEVER matched, causing the "Технические" sidebar link and "Нанять тренера" button to remain hidden for directors.

**Fix — add `LS_OWNER` constant:** Save `is_owner` as a separate localStorage item alongside the role:
```javascript
const LS_OWNER  = 'fc_owner';  // 'true' or 'false'

// In login handler (index.html):
localStorage.setItem(LS_OWNER, res.is_owner === true ? 'true' : 'false');

// In logout():
localStorage.removeItem(LS_OWNER);  // must clean ALL keys

// In redirectToCabinet() stale-token cleanup:
localStorage.removeItem(LS_OWNER);  // add alongside other removes

// Updated isDirector():
function isDirector() {
    return localStorage.getItem(LS_ROLE) === 'admin' 
        && localStorage.getItem(LS_OWNER) === 'true';
}
```

**Impact:** Without this fix, directors created via 7777 or master-password see a LIMITED admin panel (no Technical page, no "Нанять тренера" button, no admin management). All `isDirector()` guards silently fail — the director thinks the system is missing features.

### Password rules (v3)

| Role | Password rule | Set by |
|------|--------------|--------|
| **Client** | Last 2 digits of phone | Auto-generated. Admin can reset. |
| **Admin** | 4 digits | Director sets on creation. Self-change via /auth/change-password. |
| **Director** | 4+ chars | First setup: code 7777 → forced change. |

### Password hashing (SHA-256 + salt, no bcrypt)

```python
import hashlib, secrets
def _hash_password(password: str) -> str:
    salt = secrets.token_hex(8)
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${h}"
def _verify_password(password: str, hashed: str) -> bool:
    if not hashed or "$" not in hashed: return False
    salt, expected = hashed.split("$", 1)
    return hashlib.sha256((salt + password).encode()).hexdigest() == expected
```

### First-run setup flow

1. GET /auth/status → `{first_run: true}` → login page shows extra «Код активации» field
2. User enters phone + code `7777` → POST /auth/first-setup
3. Creates user role=`director`, returns `{must_change_password: true}`
4. Frontend shows forced password change (old: 7777, new: 4+ chars)
5. After change: `/auth/status` → `{first_run: false}`
6. Code `7777` is permanently dead

### Login attempt blocking

5 failed attempts from same IP → 15 min block. Login_attempts table with ip+timestamp, cleanup old entries on each check.

### Master password (emergency)

`.env`: `MASTER_PASSWORD=<secret>`. If entered with ANY phone → login as director. Only for emergencies.

## Step 15 — v4 Auth (bcrypt + is_owner + spec-compliant)

Production-grade auth upgrade from v3 (SHA-256). Brought in line with `auth-password-spec` v1.0.

### Key changes from v3

| Aspect | v3 (SHA-256) | v4 (bcrypt) |
|--------|-------------|-------------|
| Hash algorithm | SHA-256 + salt | bcrypt (12 rounds) |
| Roles | `client`, `admin`, `director` | `client`, `admin` + `is_owner` boolean |
| Director | `role='director'` | `role='admin'` + `is_owner=1` |
| Login response | `{token, role, user}` | `{token, role, is_owner, redirect_url, user}` |
| Audit | None | `password_logs` table |

### Migration strategy (zero-downtime)

New logins use bcrypt. Old SHA-256 hashes migrated on next successful login:
1. `_verify_password()` tries bcrypt first; if hash starts with `$2b$`/`$2a$` → bcrypt.checkpw. Falls back to SHA-256 for old hashes (`sha256$salt$hash` format, then legacy `salt$hash`).
2. `_migrate_to_bcrypt_if_needed()` re-hashes after successful SHA-256 verification.
3. DB column `hash_algo` tracks which algorithm was used.

### DB additions (v4)

```sql
-- Added to users:
hash_algo TEXT DEFAULT 'sha256',
is_owner INTEGER DEFAULT 0,

-- New table:
CREATE TABLE password_logs (
    id TEXT PRIMARY KEY,
    user_id TEXT, action TEXT NOT NULL, phone TEXT,
    ip_address TEXT DEFAULT '', user_agent TEXT DEFAULT '',
    timestamp TEXT DEFAULT (datetime('now'))
);
```

### Login priority (by spec)
1. Master password (`.env`) → returns `is_owner=true`, logs `login_success_master`
2. **No phone + master password** → secret technical cabinet (`is_technical=true`, redirect to `/admin/technical.html`). This bypasses all normal auth checks — the password alone grants director-level access to technical settings.
3. Activation code (`7777`) → first-run only, creates director
4. Normal login → bcrypt → SHA-256 fallback → auto-migrate

**Secret cabinet entry (July 2026 session pattern):**
```python
# In the POST /api/v1/auth/login endpoint, BEFORE the "phone required" check:
if not input_phone and password == MASTER_PASSWORD:
    token = _create_token("secret", role="director")
    return _respond_success({
        "token": token, "role": "director",
        "user": {"id": "secret", "name": "Настройки", "phone": ""},
        "master_login": True, "is_technical": True,
    })
```
Frontend checks `data.is_technical` and redirects to `/admin/technical.html`. This allows the director to access settings by entering ONLY the master password (no phone field).

### Spec-compliant `/api/login` endpoint

When the user provides a full auth spec document, add a dedicated `/api/login` endpoint that follows the spec **exactly** (rather than modifying existing endpoints). Keep existing `/api/v1/auth/login` for backward compatibility.

**Endpoint:** `POST /api/login`
**Request:** `{"phone": "...", "password": "..."}`
**Response:** `{"success": true, "token": "...", "role": "director|admin|client", "is_owner": true/false, "redirect_url": "...", "user": {...}}`

**Login page:** Replace the complex 2-step flow (check user exists → register or login) with a simple 2-field form (phone optional, password required). Submit directly to `/api/login`.

**Reference:** The spec document for «Тело в балансе» v3.0 auth module (July 2026 session) defined the exact 3-priority flow. See `references/bodybalance-tom-spec-reference.md` for the complete spec volume structure.

### Response format (v4)
```json
{"token":"...","role":"admin","is_owner":true,"redirect_url":"/admin/dashboard","user":{"id":"...","name":"...","phone":"..."}}
```

### Python venv for bcrypt
```bash
cd /opt/data/builder && uv venv && uv pip install bcrypt
# Run from project venv, update watcher:
/opt/data/builder/.venv/bin/python3 server.py
```

### Pitfalls added this session

**Redirect loop from stale localStorage**: Page "flashing" (rapid reloads) = redirect loop. Cause: `isLoggedIn()` returns true (token in localStorage) but `localStorage.getItem(LS_ROLE)` returns null (corrupted session). `redirectToCabinet()` redirects to `/booking/` which re-checks → infinite loop. **Fix:** In `redirectToCabinet()`, if role is missing, clear ALL localStorage items before redirecting:
```javascript
if (role !== 'admin' && role !== 'director' && role !== 'client') {
    localStorage.removeItem(LS_TOKEN); localStorage.removeItem(LS_PHONE);
    localStorage.removeItem(LS_ROLE); localStorage.removeItem(LS_USER); localStorage.removeItem(LS_NAME);
}
```
And in `init()` on index.html, add the same guard so the page stays on login form instead of redirecting.

- **`will-change: transform` + `translateZ(0)` on sticky header causes flicker**: Adding GPU compositing hints (`will-change: transform; transform: translateZ(0);`) to a `position: sticky` element can paradoxically cause flickering on some GPU/driver combos (Chrome, Firefox). The GPU layer promotion + sticky positioning causes continuous repaints. **Fix:** Remove GPU hints when `backdrop-filter` is already removed. Keep only `contain: layout style paint;` which isolates the header's rendering without forcing a compositing layer.

- **Calendar grid `.cal-day { aspect-ratio: 1 }` breaks layout on mobile**: The admin dashboard calendar uses `aspect-ratio: 1` on each day cell to create square dates. On mobile (<768px), with 7-column grid and small viewports, each cell becomes a tiny square (30-40px) that's too cramped to show the event count badge. When a user reports «календарь съехал на мобильной версии»:
  1. Add `aspect-ratio: auto` in the 480px media query to allow cells to shrink naturally
  2. Reduce font-size from 14px to 10px
  3. Reduce `.day-count` font-size from 10px to 7px
  4. Reduce gap from 4px to 2px
  5. Apply the same to `.cal-header` padding reduction
  6. The `.cal-day`, `.cal-cell`, `.day-cell` classes all need the mobile override, not just one of them

- **Body fade-in for Lucide icons**: Lucide icons (`lucide.createIcons()`) replace `<i data-lucide="...">` with SVGs. On slow connections, the page renders empty/styled `<i>` elements before icons appear — visible pop-in flash. **Fix:** Set `body.style.opacity = '0'` in HTML, run `lucide.createIcons()`, then fade in: `document.body.style.transition = 'opacity 0.15s ease'; document.body.style.opacity = '1';`. Also add `<link rel="preconnect">` for Google Fonts + unpkg CDN.

- **JS `togglePwdVisibility` in IIFE not accessible from onclick**: When defining password visibility toggle logic in an HTML login page, the function is commonly placed inside a `(function() { ... })()` IIFE to avoid polluting the global scope. However, `onclick="togglePwdVisibility('password', this)"` HTML attributes require the function to be GLOBALLY accessible (on `window`). The fix is NOT to remove the IIFE — keep it for other logic, but move the toggle function OUTSIDE the IIFE to global scope:
  ```javascript
  // WRONG — function inside IIFE, onclick can't reach it:
  (function() {
      function togglePwdVisibility(inputId, btn) { ... }  // not global
  })();

  // CORRECT — place before IIFE, globally accessible:
  function togglePwdVisibility(inputId, btn) {
      const input = document.getElementById(inputId);
      if (!input) return;
      if (input.type === 'password') {
          input.type = 'text';
          btn.textContent = '🙈';
      } else {
          input.type = 'password';
          btn.textContent = '👁';
      }
  }
  (function() {
      'use strict';
      // other login logic stays inside IIFE
  })();
  ```
  Test by clicking the eye icon — it should toggle between 👁 and 🙈, and the input type should change between `password` and `text`.

### Client cancel logic

- Client cancel: `hours_until = (booking_datetime - now) / 3600`. If >= cancelHours: OK, session returned to balance. If < cancelHours: block with «Позвоните администратору».
- Admin cancel: always allowed, no time check.

### v3 _require_role helper (replaces _require_auth / _admin_required / _client_required)

```python
def _require_role(auth: str, roles: list):
    """Returns (user_dict|None, role_str) or JSONResponse on error."""
    if not auth: return _respond_error(...)
    payload = _decode_token(auth.replace("Bearer ", ""))
    if not payload: return _respond_error(...)
    role = payload.get("role", "")
    if role not in roles: return _respond_error(...)
    if role == "client":
        with get_db() as conn:
            row = conn.execute("SELECT * FROM users WHERE id=?", (payload["sub"],)).fetchone()
            if not row: return _respond_error(...)
            return dict(row), role
    return None, role
```

### Shared JS globals (required by all admin pages)

#### openModal() and closeModal() in app.js

Multiple admin pages (teachers.html, technical.html, clients.html) use openModal() and closeModal() to show forms for adding/editing users, assigning abonements, etc. These MUST be defined in app.js (shared) — NOT in individual page scripts.

**Bug pattern:** Admin pages call openModal(...) but the function doesn't exist -> ReferenceError: openModal is not defined. Clicking "Hанять тренера", "Редактировать", "Назначить абонемент" does nothing silently. API works (testable via curl) but UI is broken.

**Implementation (in app.js, after showToast):**

```javascript
function openModal(html) {
    closeModal();
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.id = 'modalOverlay';
    overlay.onclick = function(e) { if (e.target === overlay) closeModal(); };
    const content = document.createElement('div');
    content.className = 'modal-content';
    content.innerHTML = html;
    overlay.appendChild(content);
    document.body.appendChild(overlay);
    requestAnimationFrame(function() {
        overlay.classList.add('active');
        content.classList.add('active');
    });
}
function closeModal() {
    const overlay = document.getElementById('modalOverlay');
    if (overlay) overlay.remove();
}
```

**Post-build verification:** Scan all admin pages for openModal() calls and verify the function exists in app.js:

```bash
grep -rn "openModal(" admin/ --include="*.html"
grep -c "function openModal" ../app.js
```

#### Modal CSS in admin-style.css

The admin CSS MUST include modal overlay and content styles. Without these, modals render as invisible overlays:

```css
.modal-overlay {
  display: flex; position: fixed; inset: 0; background: rgba(0,0,0,0.5);
  z-index: 1000; align-items: center; justify-content: center;
  opacity: 0; transition: opacity 0.2s;
}
.modal-overlay.active { opacity: 1; }
.modal-content {
  background: var(--card-bg, #fff); border-radius: 12px;
  padding: 24px; max-width: 480px; width: 90%;
  max-height: 80vh; overflow-y: auto;
  box-shadow: 0 8px 32px rgba(0,0,0,0.3);
  transform: scale(0.95); transition: transform 0.2s;
}
.modal-content.active { transform: scale(1); }
.modal-content h3 { font-size: 18px; font-weight: 700; margin-bottom: 16px; }
.modal-actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 20px; }
.input-group { margin-bottom: 12px; }
.input-group label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 4px; }
```

### Role-based endpoint groups

| Prefix | Roles | Purpose |
|--------|-------|---------|
| /api/v1/auth/ | All | Login, password change, status |
| /api/v1/admin/ | admin,director | Settings, clients, calendar, teachers, stats |
| /api/v1/director/ | director | Admin management (add/fire/reset) |
| /api/v1/client/ | client | Booking, abonement, cancel |
| /api/v1/ (public) | none | Public settings |

### Key v3 endpoints

**Auth**: GET/POST /auth/status, /auth/first-setup, /auth/login, /auth/change-password
**Director**: GET/POST/DELETE /director/admins, /director/admins/{id}/reset-password
**Admin**: GET/POST /admin/settings, GET /admin/stats, GET /admin/calendar?date=, POST /admin/booking/{id}/cancel, GET/POST /admin/clients, GET /admin/clients/{id}, POST /admin/clients/{id}/abonement, /trial, /decrement, GET /admin/teachers, POST /admin/teachers/{id}/profile, GET/POST/DELETE /admin/shifts
**Client**: GET /client/bookings, /abonement, /teachers, /settings, POST /client/book, /client/cancel/{id}

### Frontend: horizontal menu (NOT bottom tab-bar)

This user prefers **top horizontal menu bar** over bottom tabs:

```
CLIENT:   🏠 Календарь | 📅 Мои занятия | 👨‍🏫 Преподаватели | ℹ️ О клубе | 🚪 Выйти
ADMIN:    🗓️ Расписание | 👥 Клиенты | 👨‍🏫 Преподаватели | ⚙️ Настройки | 🚪 Выйти
DIRECTOR: same + 🔧 Технические настройки + 👨‍🏫 Нанять тренера
```

### ASCII wireframe spec protocol

This user provides screen designs as **detailed ASCII wireframes** with exact element positioning. These are requirements, not sketches. When received:

1. Accept as definitive spec — implement EVERY element
2. Cross-reference wireframe sections with needed API endpoints
3. Build all screens at once via parallel subagents
4. Embed the full ASCII wireframe in each subagent's context
5. Let user test and iterate via new wireframes

Example wireframe:
```
┌──────────────────────────────────────┐
│  📅 МАРТ 2026                       │
│  [<] Февраль [Март] [>]             │
│  ПН ВТ СР ЧТ ПТ СБ ВС               │
│  🟢🟡🔴⚪ color-coded days...     │
│                                      │
│  💪 Осталось: 4 из 8               │
└──────────────────────────────────────┘
```

**Pitfall**: Subagents may produce files based on older spec. When user provides new wireframes changing page structure (e.g., bottom tabs → horizontal menu), either kill old subagents or overwrite files after first batch finishes.

### v3 dispatch pattern (password auth + SaaS-dashboard design)

Dispatch 3 subagents in parallel. Each agent gets the EXACT ASCII wireframe of their pages in context. DO NOT dispatch with vague specs.

For the full implementation of the «один номер — два пароля» login algorithm (client password = last 2 digits, admin/director password = 4-digit custom password), see `references/two-password-login-algorithm.md`. This covers the exact login endpoint logic, phone normalization, password hashing, first-run setup, and testing checklist.

| Agent | Files | Context |
|-------|-------|---------|
| Login + core | index.html, app.js, style.css | Login wireframe, app.js helpers, first-run flow, CSS design token appendix |
| Client pages | client/dashboard, bookings, teachers, about | Client menu (horizontal), color-coded calendar cells (~80×80), modal with radio/time slots, info card «Осталось 4 из 8» |
| Admin pages | admin/dashboard, clients, client-profile, teachers, settings, technical, schedule | Admin sidebar (260px), two-mode calendar toggle, client filters (All/Active/🎂 Birthday/🔴 Inactive 30d), 3-column client profile (Personal/Finance/Statistics), employee management (hire/fire), mobile hamburger menu |

**After subagents complete, ALWAYS:**
1. **Verify static file serving** — ping all frontend pages via curl on the server port
2. **Run an E2E API test** — setup → login → change password → add admin → add client → book → verify stats
3. **Add mobile responsiveness** — see «Mobile adaptation» section below
4. **Set up cron watcher** for server auto-restart

### Mobile adaptation (REQUIRED post-build step)

After the desktop-first build, add mobile responsiveness as a separate step:

**For admin sidebar:**
```css
@media (max-width: 768px) {
  .sidebar {
    width: 220px;
    transform: translateX(-100%);
    transition: transform 0.25s;
  }
  .sidebar.open { transform: translateX(0); }
  .sidebar-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); z-index: 99; display: none; }
  .sidebar-overlay.active { display: block; }
  .main-content { margin-left: 0; }
  #menuBtn { display: flex !important; }
}
```

**For admin:** compact pagination, stat cards stacked, 3-column profile grid → 1 column, full-width modals with 95% width, page-body padding 16px.
**For client pages:** compact header (60px, smaller nav links), stack cards, reduce calendar cell size to 40-48px, enable horizontal table scroll with `overflow-x: auto` and `min-width: 500px`.
**Basic rules for all:** `:root { --padding-x: 16px; }` at 640px breakpoint.

### FastAPI static file serving (catch-all vs mount)

**WRONG** — `app.mount("/", StaticFiles(...))` catches ALL paths including `/api/v1/*`:

```python
app.mount("/", StaticFiles(directory="static", html=True))  # BREAKS API ROUTES
```

**CORRECT** — define a catch-all route AFTER all API routes:

```python
from fastapi.responses import FileResponse

@app.get("/")
async def serve_root():
    file_path = STATIC_DIR / "index.html"
    if file_path.exists():
        return FileResponse(str(file_path))
    return _respond_error("NOT_FOUND", "Not found", 404)

@app.api_route("/{path:path}", methods=["GET"])
async def serve_static(path: str):
    if path.startswith("api/"):
        return _respond_error("NOT_FOUND", "Not found", 404)
    file_path = STATIC_DIR / path
    if not file_path.exists():
        file_path = STATIC_DIR / "index.html"
    if file_path.exists() and file_path.is_file():
        return FileResponse(str(file_path))
    return _respond_error("NOT_FOUND", "Not found", 404)
```

**Critical:** The health endpoint (`GET /api/v1/health`) and ALL API routes must be defined BEFORE the catch-all route in the code. FastAPI matches routes top-to-bottom, so API routes defined earlier take priority over the catch-all.

## Subagent delegation patterns (legacy — v1/v2 only)

For building a booking CRM, dispatch 3 subagents in parallel:

| Agent | Task | Output |
|-------|------|--------|
| Backend | Full `server.py` with all API endpoints | FastAPI + SQLite + JWT |
| Client pages | `login.html`, `profile.html` | Auth + personal cabinet + history |
| Admin panel | `admin/clients.html`, `admin/bookings.html` | Client management, booking management |

After they finish, update `index.html` yourself (the main entry page with phone-based routing) and all tab-based UI files. Then restart server and verify all pages.

### Tab-based UI pattern (v2+)

This user prefers **tab-based navigation** over separate pages. Both admin and client get an in-app tab bar:

**Admin tabs (3):**
| Tab | Content | API calls |
|-----|---------|-----------|
| ⚙️ Настройки | Equipment CRUD, hours, passes, closed days | GET/POST `/api/v1/admin/settings` |
| 📅 Календарь | Calendar grid with booking slots per date | GET `/api/v1/admin/calendar?date=`, POST cancel |
| 👥 Клиенты | Client list + search + card (abonement + history) | GET `/api/v1/admin/clients`, GET `/{id}` |

**Client tabs (4):**
| Tab | Content | API calls |
|-----|---------|-----------|
| 📅 Запись | Calendar + free slots + booking | GET `/api/v1/client/calendar?date=`, POST `/api/v1/client/book` |
| 📋 Абонемент | Current abonement + upcoming + history | GET `/api/v1/client/profile`, `/abonement/history` |
| 📞 Контакты | Club phone (click-to-call), address, map link | — |
| 🛒 Купить | List of passes with prices, "Оформить" button | GET `/api/v1/admin/settings` (for passes) |

**Implementation:** Single HTML container (index.html for client, admin.html for admin) with tab switching via JS (hide/show sections). No page reload on tab switch.

### Single-URL entry flow (v2+)

The entry page (index.html) shows ONLY a phone input:
1. Enter phone → POST `/api/v1/auth/check`
2. **88888888** → ask for admin code (9999) → POST `/api/v1/auth/login` → admin panel
3. **9999 (direct admin code)** → (optional shortcut) bypass /auth/check, call /auth/login directly → admin panel
4. **New phone** → show name field → POST `/api/v1/auth/register` → client cabinet
5. **Existing phone** → POST `/api/v1/auth/login` → client cabinet

No separate login page, no URL routing. The phone input IS the login. All client/admin components are in-app tabs, not separate URLs.

**Admin login UX — user may prefer direct code entry:**
The two-step flow (enter 88888888 → enter 9999) is correct but some users find it confusing. A simpler alternative: intercept `9999` in the phone field and go directly to the admin panel in one step. Implementation in index.html:

```javascript
// Phone input: allow 4-digit admin code to enable the button
phoneNextBtn.disabled = val.length < 10 && val !== '9999';

// Click handler: intercept 9999 before API call
phoneNextBtn.addEventListener('click', async function() {
  const digits = phoneInput.value.replace(/\D/g, '');
  if (digits === '9999') {
    const loginData = await apiPost('/auth/login', { phone: '88888888', code: '9999' });
    localStorage.setItem(LS_TOKEN, loginData.token);
    localStorage.setItem(LS_PHONE, '88888888');
    localStorage.setItem(LS_ROLE, 'admin');
    localStorage.setItem(LS_NAME, 'Администратор');
    redirectToCabinet();
    return;
  }
  // ... normal phone flow continues
});
```

This pattern means the backend doesn't change — the frontend just translates `9999` into the existing admin login call.

### Subagent brief template

Each subagent needs: design system reference (colors, fonts), exact file paths, exact API endpoint names, and the full list of fields/models. Be explicit about field name compatibility (e.g. support both `equip_id` and `equipId`).
