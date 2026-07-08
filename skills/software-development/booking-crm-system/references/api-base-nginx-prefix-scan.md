# API_BASE nginx prefix scan — batch detection & fix

When the CRM is proxied behind nginx with a path prefix (e.g., `/booking/` → `localhost:8110`), ALL JavaScript `API_BASE` values must include the prefix. This reference gives exact commands to detect and fix the issue across the entire project.

## Detection

```bash
cd /opt/data/builder/tele-v-balance

# 1. Find all API_BASE definitions — these must ALL include /booking
echo "=== All API_BASE definitions ==="
grep -rn "const API_BASE" --include="*.html" --include="*.js" . | grep -v node_modules

# 2. Specifically find ones MISSING the /booking prefix
echo "=== WRONG (no /booking prefix) ==="
grep -rn "const API_BASE = '/api" --include="*.html" --include="*.js" .

# 3. Find old-style window.location.pathname-based definitions
echo "=== OLD STYLE (window.location.pathname) ==="
grep -rn "window.location.pathname.*API_BASE" --include="*.html" --include="*.js" . | grep -v node_modules
```

## Batch fix

### Case A: client pages with inline `'/api/v1'`

8+ client pages define their own `API_BASE` inline. Fix all at once:

```bash
cd /opt/data/builder/tele-v-balance
sed -i "s|const API_BASE = '/api/v1'|const API_BASE = '/booking/api/v1'|g" \
  client/dashboard.html client/bookings.html client/booking.html \
  client/abonement.html client/buy.html client/contacts.html \
  client/teachers.html client/about.html
```

### Case B: admin/bookings.html (different pattern)

This page may have `(...window.location...) + '/api'` (note: `/api` NOT `/api/v1`):

```bash
sed -i "s|const API_BASE = (window.location.pathname.startsWith('/booking') ? '/booking' : '') + '/api';|const API_BASE = '/booking/api/v1';|g" admin/bookings.html
```

### Case C: admin.js (old/unused)

Root-level `admin.js` may have the same old pattern:

```bash
sed -i "s|const API_BASE = (window.location.pathname.startsWith('/booking') ? '/booking' : '') + '/api';|const API_BASE = '/booking/api/v1';|g" admin.js
```

### Case D: login.html and profile.html (old pages)

These pages use `API_BASE + '/api/...'` — set the base WITHOUT `/api/v1`:

```bash
sed -i "s|const API_BASE = window.location.pathname.startsWith('/booking') ? '/booking' : '';|const API_BASE = '/booking';|g" login.html profile.html
```

If you previously changed them to `/booking/api/v1`, fix back:

```bash
sed -i "s|const API_BASE = '/booking/api/v1';|const API_BASE = '/booking';|g" login.html profile.html
```

## Verification

After fixing, re-scan:

```bash
cd /opt/data/builder/tele-v-balance

# Should return ZERO results
echo "Still broken (no /booking prefix):"
grep -rn "const API_BASE = '/api" --include="*.html" --include="*.js" . | grep -v node_modules

# Should show ALL definitions with /booking/
echo "All definitions now:"
grep -rn "const API_BASE" --include="*.html" --include="*.js" . | grep -v node_modules

# Test via nginx
curl -s -o /dev/null -w "Login page: HTTP %{http_code}\n" http://91.132.57.16/booking/
curl -s -o /dev/null -w "API login: HTTP %{http_code}\n" \
  -X POST http://91.132.57.16/booking/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"phone":"9999","password":"9999"}'
```

## Root cause analysis

The reason this happens: admin pages load `../app.js` which provides a single shared `API_BASE`. Client pages define `API_BASE` inline in their own `<script>` tags, creating 8+ independent definitions that must each be updated after an nginx prefix change. Any new client page added later will also need this fix.

## Architecture note

If this becomes a recurring issue, consider:
1. Refactoring client pages to use the shared `API_BASE` from `app.js` instead of defining their own
2. Adding a build step that sets `API_BASE` from a single config file
3. Using `<meta name="api-base" content="/booking/api/v1">` in every HTML `<head>` and reading it with `document.querySelector('meta[name=api-base]').content`
