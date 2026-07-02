# Ghost sections in static rebuild output

## Symptom

User deletes a section via the admin panel. API returns `{ok: true}`, 
but the section still appears on the site (`index.html`).

## Root cause

Static-rebuild architecture:

1. Admin panel → API → modifies `sections.json` (data is correct)
2. Site = `index.html` — a **static snapshot** from the last build
3. Build script not called automatically after DELETE/PUT

Deleting from JSON ≠ deleting from the site. Until `build.php` / `build.py` 
re-runs, the old HTML remains in the output.

## Validation

```bash
# Compare counts
python3 -c "import json; print(len(json.load(open('sections.json'))))"
grep -c 'fullscreen-overlay' index.html  # should match
```

## Fix

### Auto-rebuild after delete in admin JS

```javascript
async function confirmDelete() {
  const id = deleteTargetId;
  closeDeleteModal();
  const r = await fetch('/api/sections/' + id, { method: 'DELETE' });
  const data = await r.json();
  if (data.ok) {
    await load();
    await fetch('/api/build');  // rebuild immediately
  }
}
```

### Manual rebuild

```bash
curl -X POST http://localhost:5000/api/build
```

## Prevention

Any data change (DELETE, PUT, POST, DnD reorder) requires a rebuild. 
The admin panel should call the build endpoint programmatically after 
every mutation, not rely on the user clicking "Rebuild" manually.
