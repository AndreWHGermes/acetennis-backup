# Session: 12.06.2026 — Marketplace Pivot & Multi-Page Architecture

## Key Decisions Made

### 1. Not a CRM — It's a Marketplace
The user clarified emphatically that this is NOT a CRM for employee management. It's a multi-sided marketplace where:
- Client places an order (staircase)
- Surveyor measures and photographs
- Manufacturer builds and installs
- System owner operates the platform and collects margin
- Manager function is automated by AI agent

### 2. Architecture Pivot from Cocorico Research
Research covered: Sharetribe, Cocorico, Osclass, WooCommerce, Django-eco, and RoR marketplace engines.
**Conclusion:** Custom Django + aiogram bot provides more control than modifying Cocorico (Symfony PHP). The anonymous bidding mechanic and Telegram-first access are too specific.

### 3. Multi-Page (> SPA)
User rejected single-page SPA: "ты как будто делаешь одностраничный сайт а нужно многостраничную структуру"
New structure: separate HTML files per role (admin, surveyor, manufacturer, client) sharing core-data.js.

### 4. Entry Screen: Four Buttons, No Manager
Final entry screen layout (locked):
1. 👑 Administrator
2. 📐 Surveyor
3. 🏭 Manufacturer
4. 👤 Client (phone- login)

### 5. Balance Display Must Be Three-State
Each partner sees: заработано (paid), в работе (frozen), ожидается (expected). Never summed into one number.

### 6. Financial Model = Margin, Not Commission
Client price − Manufacturer bid − Partner commissions = System profit.
Manufacturer NEVER sees client price. Client NEVER sees manufacturer bid.

## Technical Details

### JS Loading Issue
The production index.html failed to load because:
- Cloud Server did not update files were successfully transferred
- Docker container had old cached layers
- Fix: rebuild container with `--no-cache` or verify file timestamps match

### Caddy DNS Resolution
`crm.spbstairs.info` didn't work because DNS A record wasn't set on Reg.ru. Used `crm.91.132.57.16.nip.io:8080` as fallback with `tls internal`.
Production fix: add A record via Reg.ru API or use the existing `app.spbstairs.info` subdomain.

### Nginx MIME Types
nginx:alpine includes `application/javascript js;` in `/etc/nginx/mime.types` by default, but served .js files still failed in some browsers. The safest approach is inline JS in index.html.

### Docker Build Context
The Dockerfile uses `COPY . /usr/share/nginx/html/` which copies the Dockerfile itself into the nginx html dir. Not a problem for serving, but wastes a few bytes. Better: use `.dockerignore` with `Dockerfile` in it.
