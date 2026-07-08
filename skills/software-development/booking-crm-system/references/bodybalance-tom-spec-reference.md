# Spec Reference: «Тело в балансе» — System Booking (July 2026)

This file captures the actual spec structure produced for the «Тело в балансе» project, as a live example of the multi-volume spec pattern.

## Volumes produced

| Том | File | Content |
|-----|------|---------|
| Том 1 | `bodybalance-tom1-concept.md` | Concept, stack (FastAPI+SQLite+static), single-URL entry logic, roles (admin/client), BUS rules (10 items), tab structure |
| Том 2 | `bodybalance-tom2-backend-api.md` | Project structure, DB schema (users/bookings/abonement_history), all API endpoints under `/api/v1/`, JWT auth, settings format |
| Том 3 | `bodybalance-tom3-uiux.md` | Design reference (Sport Priority), entry flow screens, admin tabs (3), client tabs (4), mobile-first |
| Том 4 | `bodybalance-tom4-deploy.md` | Architecture diagram, file layout, startup command, cron watcher script, backup script, verification commands |

## Key architectural decisions from this project

| Decision | Rationale |
|----------|-----------|
| **Single URL** — one page, phone-based routing (88888888→admin, new→register, existing→LK) | User explicitly rejected using separate URLs for different roles |
| **Tab-based UI** — admin:3 tabs, client:4 tabs (no page reload on tab switch) | Same reason — user wanted it simpler |
| **Admin code 9999** — hardcoded, not in settings | Easier for non-technical admin |
| **Abonement_history table** — separate from users table | Needed for "история прошлых абонементов" feature in client card |
| **API under `/api/v1/` prefix** | Clean versioning, matches StairsOS pattern |
| **Response format** — `{"success": true/false, "data": ..., "error": {...}}` | Consistent across all endpoints |

## Common bugs found in subagent code

1. **Auth header** — subagent writes `auth: str = Header("")` which FastAPI interprets as `Auth:` header (not `Authorization:`). Fix: `authorization: str = Header(None, alias="Authorization")`.
2. **`***` in function signatures** — subagent occasionally writes `***` instead of `=`. Fix: global search-replace `str *** ` → `str = ` (with space after `= `).
3. **Orphaned `ed(authorization)`** — from bad find-replace operations: `_admin_required(authorization or "")ed(...)`. Fix: search for double-method calls.
4. **Missing `):`** — multi-line function signatures often lose closing parenthesis+colon. Fix: check all multi-line defs.

## Python env lesson

The system `python3` (`/usr/bin/python3`) uses `/opt/data/home/.local/lib/python3.13/site-packages`. The Hermes venv (`/opt/hermes/.venv/`) has different packages. Packages installed via `uv` go into /opt/hermes/.venv/ by default.

**Always run with:** `/opt/hermes/.venv/bin/python3 server.py`
**Never use:** `python3 server.py` (will fail on `import jwt` if jwt not installed system-wide)
