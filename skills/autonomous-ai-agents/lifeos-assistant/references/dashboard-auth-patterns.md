# Dashboard Auth Patterns (LifeOS)

## HTTP Basic Auth — Full Setup

For a FastAPI dashboard that needs password protection:

### 1. Imports and config

```python
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi import Depends, HTTPException, Request

security = HTTPBasic(auto_error=False)
AUTH_USER = os.getenv("LIFEOS_USER", "ace")
AUTH_PASS = os.getenv("LIFEOS_PASS", secrets.token_urlsafe(8))
```

### 2. Verify function

```python
async def verify_auth(request: Request, credentials: HTTPBasicCredentials = Depends(security)):
    """HTTP Basic + Telegram Init Data"""
    # HTTP Basic
    if credentials:
        if credentials.username == AUTH_USER and credentials.password == AUTH_PASS:
            return True
    # Telegram Mini App (optional)
    init_data = request.headers.get('x-telegram-init-data', '')
    tg_id = verify_telegram_init(init_data)
    if tg_id and tg_id in ALLOWED_TG_IDS:
        return True
    raise HTTPException(status_code=401, detail="Unauthorized",
                        headers={"WWW-Authenticate": "Basic"})
```

### 3. Apply to EVERY route

Every `@app.get()` and `@app.post()` MUST have `auth: bool = Depends(verify_auth)`:

```python
@app.get("/", response_class=HTMLResponse)
def index(auth: bool = Depends(verify_auth)):  # ← CRITICAL
    ...

@app.get("/api/tasks")
def list_tasks(auth: bool = Depends(verify_auth)):
    ...
```

### 4. Run with password

```bash
export LIFEOS_PASS="mypassword" && export LIFEOS_USER="ace" && \
  .venv/bin/uvicorn main:app --host 0.0.0.0 --port 7777
```

## Common Pitfalls

### Forgetting auth on root `/` route

The HTML index page (`/`) is the most commonly forgotten route. Without `Depends(verify_auth)`, the dashboard loads for everyone — API returns 401, but the user sees a blank page and is confused.

**Fix:** Check EVERY `@app.get()` and `@app.post()` in the file for the auth dependency. Always use `grep`:
```bash
grep -n "@app.get\|@app.post" main.py | wc -l   # count all routes
grep -c "Depends(verify_auth)" main.py             # count protected routes
# If mismatch, find the unprotected routes:
grep -n "@app.get\|@app.post" main.py | grep -v "Depends(verify_auth)"
```

### Nested function with Depends()

```python
# WRONG — nested function creates DI dead-end
async def verify_auth(request: Request):
    async def verify_auth(request: Request, credentials: HTTPBasicCredentials = Depends(security)):
        # This code is NEVER reached
        ...
    return True  # Always returns True, ignores Depends

# CORRECT — top-level function
async def verify_auth(request: Request, credentials: HTTPBasicCredentials = Depends(security)):
    ...
```

**Symptom:** All requests return 200 even without credentials. The browser never prompts for password.

**Root cause:** `Depends(security)` inside a nested function is never resolved by FastAPI — the outer function gets called instead, which just returns `True`.

## Combined Auth Strategy

For production, combine multiple auth mechanisms in a single `verify_auth`:

1. **HTTP Basic Auth** — simplest, works for browser access
2. **Telegram Init Data** — for Telegram Mini App users
3. **Auth via query param** — for direct links from Telegram (pass `tg_init`)

Fall through all checks, if none pass -> 401.
