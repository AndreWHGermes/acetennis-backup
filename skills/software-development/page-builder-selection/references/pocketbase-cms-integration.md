# PocketBase + GrapesJS CMS Integration

> ⚠️ **DELETED 25.06.2026** — PocketBase процесс остановлен, все файлы удалены (бинарник, pb_data, pb_migrations, pb_public). Удалено по запросу Фёдора. Этот документ оставлен для истории — не пытайся восстановить или использовать.

## Demo setup (25.06.2026)

Demo running at: http://91.132.57.16:8094/
PocketBase admin: http://91.132.57.16:8094/_/ (admin@demo.local / demodemo123)

## Architecture

PocketBase serves:
- Static frontend (GrapesJS editor) from `pb_public/index.html`
- REST API for pages CRUD at `/api/collections/pages/records`
- Admin UI at `/_/`

All on the same origin — no CORS configuration needed.

## Files on host

```
/root/
├── pocketbase            # Go binary (39MB)
├── pb_data/              # SQLite database
│   ├── data.db
│   └── ...
├── pb_public/
│   └── index.html        # GrapesJS editor frontend
└── pb.log                # Server log
```

## Collection schema: `pages`

| Field    | Type | Required | Unique | Notes |
|----------|------|----------|--------|-------|
| title    | text | yes      | no     | Display name |
| slug     | text | yes      | yes    | URL-friendly |
| content  | text | no       | no     | Plain text excerpt |
| html     | text | no       | no     | Full GrapesJS HTML |
| template | text | no       | no     | Template type (default/landing/blog) |

## Rules (demo mode)

All rules are empty string = public access (no auth required):
- listRule, viewRule, createRule, updateRule, deleteRule = ""

For production, restrict these.

## PocketBase startup

```bash
cd /root
nohup ./pocketbase serve --http=0.0.0.0:8094 --dir=./pb_data > pb.log 2>&1 &
```

## Clean shutdown

```bash
# Find and kill PocketBase
kill $(pgrep pocketbase) 2>/dev/null

# Remove all files
rm -rf /root/pocketbase /root/pb_data /root/pb_migrations /root/pb_public /root/pb_hooks /root/pb.log

# Verify
ss -tlnp | grep 8094  # should return nothing
```

No systemd service or Caddy entry needed cleanup — PocketBase ran directly via nohup.

## Key lessons

1. **Same-origin architecture** — frontend in pb_public/ means no CORS issues
2. **PocketBase is NOT behind Caddy** — runs directly on port 8094 (not reverse-proxied)
3. **Autosave via events** — use `editor.on('component:update component:add component:remove styleManager:change', saveFn)` not `editor.on('update')`
4. **No prompt() in UI** — use input fields instead (browser-based automation breaks on alert/prompt/confirm dialogs)
5. **PocketBase rules** — empty string = public, null = no access, a JS expression = filtered access
