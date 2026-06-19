# Vue 3 + FastAPI CRM Pattern (14 June 2026)

## Session Summary

Built a production-grade CRM backend (FastAPI + SQLite async + SQLAlchemy + JWT auth) and Vue 3 frontend (Vite + TypeScript + Tailwind) for the stairs business. Replaced the static HTML prototype with a proper SPA backend. Deployed as two Docker containers behind Caddy.

## Key Files Created/Modified

### Backend
- `backend/app/main.py` — FastAPI entry point with lifespan (create_all + seed), CORS
- `backend/app/database.py` — Async SQLite engine + session factory
- `backend/app/config.py` — Settings from env vars (DB URL, JWT secret, etc.)
- `backend/app/models/models.py` — 19 SQLAlchemy models (User, Client, Lead, SiteVisit, Measurement, Quote, QuoteItem, Contract, Payment, Document, Material, ProductCatalog, Service, DeliveryZone, Fitting, ConfigCoefficient, LeadLog + Partner view)
- `backend/app/schemas/auth.py` — Pydantic schemas (LoginRequest, TokenResponse)
- `backend/app/utils/security.py` — PIN hashing (bcrypt-like), JWT create/verify
- `backend/app/dependencies.py` — get_current_user dependency (extract user from JWT)
- `backend/app/routers/auth.py` — POST /api/auth/login, POST /api/auth/refresh
- `backend/app/routers/clients.py` — GET/POST /api/clients/, GET /api/clients/{id}
- `backend/app/seed.py` — 6 users (admin, surveyor, manufacturer, manager, 2 partners) + 11 real clients

### Frontend
- `frontend/src/api/client.ts` — Axios instance with JWT interceptor + auto-refresh
- `frontend/src/stores/auth.ts` — Pinia auth store (login, logout, token persist)
- `frontend/src/router.ts` — Vue Router (login / dashboard / kanban / clients / client/:id)
- `frontend/src/views/shared/DashboardView.vue` — Role-aware dashboard with stats, funnel, quick actions
- `frontend/src/components/layout/AppLayout.vue` — Layout with role-aware bottom navigation
- `frontend/src/views/auth/LoginView.vue` — Phone + PIN login form

## Critical Commands (copy-paste for next deploy)

```bash
# Reset DB + restart backend
rm -f /opt/data/stairs-crm/backend/stairs_crm.db
kill $(pgrep -f 'uvicorn')
cd /opt/data/stairs-crm/backend && .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8765 &

# Build frontend
cd /opt/data/stairs-crm/frontend && rm -rf dist && npm run build

# Deploy to host
tar czf /tmp/frontend.tgz -C dist .
sshpass -p '@ceTenn1s' scp /tmp/frontend.tgz root@91.132.57.16:/root/stairs-frontend/
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 \
  "cd /root/stairs-frontend && tar xzf frontend.tgz && rm frontend.tgz"
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 \
  "docker exec stairs-frontend nginx -s reload"

# Test
curl -sk https://app.spbstairs.info | head -5
curl -sk https://app.spbstairs.info/api/health
```

## Common Errors and Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `sqlite3.OperationalError: no such column: clients.quote_amount` | DB was created before model added new columns | Delete .db file and restart (SQLite doesn't support ALTER TABLE ADD COLUMN automatically) |
| `HTTP 500` on login | No users in DB (lifespan seed didn't run) | Check lifespan runs create_all BEFORE seed query |
| `HTTP 500` on /api/clients/ | New fields (surveyor_id, manufacturer_id, etc.) not in column list | Must re-create DB from scratch |
| Caddy returns empty body | Caddy proxies to container IP instead of localhost | `reverse_proxy localhost:8760` not `172.17.0.4:8760` |
| nginx `try_files` breaks API calls | Wrong config | API requests go to `/api/` which is proxied; everything else goes to `index.html` |

## Architecture Decision Notes

1. **Single port for frontend+backend via nginx** — one domain, one nginx container on one port. Nginx proxies `/api/*` to FastAPI backend on :8765. Caddy only knows about :8760 (frontend).
2. **Dashboard first** — user explicitly asked for Dashboard as first page (not login, not kanban). Router redirects `/` → `/dashboard`. Login view only shows when unauthenticated.
3. **Phone normalization** — `/api/auth/login` accepts any phone format (with/without spaces, dashes, +7 or 8 prefix, digits only). Normalizes to `+7 (XXX) XXX-XX-XX`.
4. **Seed on startup** — `lifespan` creates tables and seeds data atomically on every restart. If DB already exists and has data, seed functions early-return.
5. **No TypeScript type speculation** — use `any[]` for API response arrays to avoid type mismatch between API shape and TS compiler. Computed arrays over objects for v-for to avoid TS strict errors.
