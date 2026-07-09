# AI Page Builder — Architecture v3 (July 2026)

See `/opt/data/builder/ARCHITECTURE.md` for the full document.

## Quick reference

**Stack:** PHP 8.2 API + vanilla JS SPA + JSON files (no DB, no React)
**Port:** 8094 (Docker container `builder`)

**Key principles:**
- User never works with HTML directly — HTML, CSS, JS are all generated
- Internal Document Model (UUID tree) is the single source of truth
- All changes via Command Bus — undo/redo for any action
- Every element has UUID + user-editable HTML id

**Three-tier architecture:**
```
UI (vanilla JS SPA) ⟷ PHP API ⟷ Domain (Document Model + Engines) ⟷ Storage (JSON files)
```

**Structural hierarchy:**
```
Page → Section (full width) → Container (max-width 1170px) → Grid/Columns/Card → blocks
```

**API endpoints:** /api/page/{list|get|create|save|delete}, /api/block/{insert|delete|move|update|duplicate|undo|redo}
