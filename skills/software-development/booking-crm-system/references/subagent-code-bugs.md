# Common bugs found in subagent code (July 2026 update)

## Auth Header Bugs

1. **Auth header** — subagent writes `auth: str = Header("")` which FastAPI interprets as `Auth:` header (not `Authorization:`). Fix: `authorization: str = Header(None, alias="Authorization")`.

2. **`***` in function signatures** — subagent occasionally writes `***` instead of `=`. Fix: global search-replace `str *** ` → `str = ` (with space after `= `).

3. **Orphaned `ed(authorization)`** — from bad find-replace operations: `_admin_required(authorization or "")ed(...)`. Fix: search for double-method calls.

4. **Missing `):`** — multi-line function signatures often lose closing parenthesis+colon. Fix: check all multi-line defs.

## Response Format Bug (NEW - July 2026)

**`HTTPException` wraps in `{"detail": {...}}`** — When `_respond_error` uses `raise HTTPException(detail={"success": false, ...})`, FastAPI serializes the body as:
```json
{"detail": {"success": false, "error": {"code": "...", "message": "..."}}}
```
The frontend checks `json.success` (expecting `false`) but finds `undefined` — the `success` key is nested inside `detail`. This causes the generic "Ошибка запроса" fallback message to appear.

**Fix:** Use `JSONResponse(content=...)` instead:
```python
from fastapi.responses import JSONResponse

def _respond_error(code, message, status_code=400):
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "error": {"code": code, "message": message}}
    )
```
Then ensure ALL call sites use `return _respond_error(...)` (not bare calls) since it no longer raises an exception.

**Same fix applies to `_admin_required` and `_client_required`** — these also use `raise HTTPException(...)` which has the same `detail`-wrapping issue.

## Stats Field Naming

Subagent backends tend to return nested stats:
```json
{"today": {"bookings": 5}, "week": {"bookings": 12}}
```
While subagent frontends expect flat:
```json
{"today_bookings": 5, "week_bookings": 12}
```
**Fix:** Define exact field names in the API spec before dispatching, and verify both sides match during review.

## Client Calendar Double Auth Line

Subagent sometimes writes both a function-signature `authorization: str = Header(...)` AND a standalone copy of the same line inside the function body. This creates an indentation error. Fix: remove the inner copy.

## Phone input validation must accept admin code shortcut

When the frontend intercepts `9999` as a direct admin login, two places need updating:

1. **Button enable**: `phoneNextBtn.disabled = val.length < 10` blocks 4-digit input. Change to `val.length < 10 && val !== '9999'`.

2. **Click handler order**: The `digits === '9999'` check must come BEFORE the `digits.length < 10` length check, or the shortcut never reaches the admin login code.

## Client Pages Using `fetch()` Without Auth Token

Subagent client pages sometimes call `fetch(API_BASE + '/client/...')` directly instead of using `apiGet()` from `app.js`. These calls MISS the `Authorization` header and return 401.

**Detection:**
```bash
grep -rn "fetch(API_BASE" admin/ client/ *.html | grep -v "\.js"
```

**Fix:** Replace with `apiGet()` or add `headers: apiHeaders()`:
```javascript
// WRONG — no auth header:
let res = await fetch(API_BASE + '/client/settings').then(r => r.ok ? r.json() : null);

// CORRECT — uses auth from app.js:
let res = await apiGet('/client/settings').catch(() => null);
```

## Python Env Lesson

The system `python3` (`/usr/bin/python3`) uses `/opt/data/home/.local/lib/python3.13/site-packages`. The Hermes venv (`/opt/hermes/.venv/`) has different packages. Packages installed via `uv` go into `/opt/hermes/.venv/` by default.

**Always run with:** `/opt/hermes/.venv/bin/python3 server.py`
**Never use:** `python3 server.py` (will fail on `import jwt` if jwt not installed system-wide)
