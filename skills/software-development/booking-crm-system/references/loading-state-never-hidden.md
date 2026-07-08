# Loading State Never Hidden on Error

A common bug in admin/client dashboard pages: when `initDashboard()` (or equivalent) throws an error, the `catch` block shows an error toast but **never hides the loading spinner**.

## The bug pattern

```javascript
// admin/dashboard.html and similar pages
async function initDashboard() {
  try {
    settings = await apiGet('/admin/settings');  // ← if this throws...
    // ... more code ...
    renderCalendar();
    document.getElementById('loading').classList.add('hidden');   // ← never reached
    document.getElementById('mainContent').classList.remove('hidden');  // ← never reached
  } catch (err) {
    showToast('Error loading: ' + err.message, 'error');  // ← toast shown
    // ← BUT loading spinner NEVER hidden!
  }
}
```

**Result:** The page shows "Loading..." forever. The user thinks the page is broken/hung. They see the toast flash briefly but can't read it before the loading state persists.

## The fix

Always hide the loading state in BOTH the success path AND the error path:

```javascript
async function initDashboard() {
  const loading = document.getElementById('loading');
  const mainContent = document.getElementById('mainContent');
  
  try {
    settings = await apiGet('/admin/settings');
    // ... success path ...
  } catch (err) {
    showToast('Error: ' + err.message, 'error');
    // FALL BACK: show empty content instead of infinite spinner
    document.getElementById('statBooked').textContent = '—';
    document.getElementById('statFree').textContent = '—';
    document.getElementById('statAdmins').textContent = '—';
    renderCalendar();  // show empty calendar
  } finally {
    // ALWAYS hide loading
    if (loading) loading.classList.add('hidden');
    if (mainContent) mainContent.classList.remove('hidden');
  }
}
```

Alternatively, use `finally` to ensure cleanup runs regardless:

```javascript
try {
  // load data...
} catch (err) {
  // handle error...
} finally {
  loading.classList.add('hidden');
  mainContent.classList.remove('hidden');
}
```

## Files affected (from FitClub CRM build)

- `admin/dashboard.html:156-180` — initDashboard() catch doesn't hide loading
- `admin/schedule.html` — similar pattern
- `admin/teachers.html:84-91` — has the correct pattern (hides in both paths) ✓
- `admin/clients.html:124-138` — correct pattern ✓
- `admin/settings.html:176-179` — correct pattern ✓

## Detection

Search for patterns where `loading.classList.add('hidden')` and `classList.remove('hidden')` appear only in the success path but not in the error catch:

```bash
grep -rn "classList.*hidden" admin/ client/ --include="*.html" | grep -B2 "catch"
```

Any page where `loading` is shown before the try block but only hidden inside the try (not in the catch) needs fixing.
