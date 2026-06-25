# GrapesJS Page Builder — Tool Selection & Setup

## Decision Summary (24.06.2026)

**Chosen tool:** GrapesJS (BSD-3, 26K ⭐ GitHub, ~884K npm downloads/month)
**RLM Score:** 88/100 (vs TipTap 68/100)

### Why not alternatives?

| Tool | Reason rejected |
|------|----------------|
| **Payload CMS** | No drag-and-drop, heavy (Postgres), bad for "give to client" model |
| **Editor.js** | Architectural: flat block array, no nested blocks, no grid/columns |
| **TipTap** | Would require 2-3 months to build what GrapesJS gives in 2 days |
| **BlockNote** | React-only, weak ecosystem, no page builder capabilities |

## Fyodor's Requirements Covered

| Requirement | How GrapesJS covers it |
|-------------|----------------------|
| Editable CSS Grid | `grapesjs-plugin-toolbox` plugin — visual grid editor with directing lines, fr/px/%, auto-fill, gap |
| Editable columns | Built-in flexbox grid + CSS Grid plugin |
| All Gutenberg blocks | BlockManager.add() API for: headings, text, images, buttons, quotes, lists, dividers, video, maps, embeds |
| Slider (carousel) | BlockManager.add('slider') — CSS scroll-snap based, or community plugin `grapesjs-component-carousel` |
| Card block | BlockManager.add('card') — self-contained block, or `card-row` for 3-card grid row |
| Drag-and-drop | Built-in WYSIWYG canvas |

## Setup Notes

### Quick demo (self-contained HTML via BlockManager.add)

When plugins lack CDN/standalone dist files (as `grapesjs-blocks-basic` does), add blocks directly through the API:

```js
editor.BlockManager.add('grid-2col', {
  label: '2 колонки',
  category: '📐 Сетка',
  content: '<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:20px;">...'
});
```

### CSS Grid Plugin

```bash
npm install grapesjs-plugin-toolbox
```

```js
editor = grapesjs.init({
  plugins: ['grapesjs-plugin-toolbox'],
  pluginsOpts: {
    'grapesjs-plugin-toolbox': { panels: true, traitsInSm: true }
  }
});
```

### Port Allocation (for demos)

| Project | Port | Caddy Config |
|---------|------|-------------|
| GrapesJS Demo | 8092 | `file_server` from `/var/www/grapesjs-demo/` |

### Deploy Pitfalls (from practice)

1. **chmod after scp** — files arrive as 600 (root), Caddy serves as caddy user. **Always**:
   ```bash
   chmod 644 /var/www/<project>/* && chown caddy:caddy /var/www/<project>/*
   ```
2. **caddy fmt before reload** — without `fmt`, Caddyfile changes may not apply
3. **Port conflict** — check `grep -c ':<PORT>' /etc/caddy/Caddyfile` before deploying

## Business Model Integration

Three delivery tiers for clients:

1. **Subscription** — client pays monthly. Site on our server. GrapesJS editor available for content editing. Hermes monitors uptime/backups.
2. **Backup server** — static copy on separate VPS. No admin panel. SSH+Caddy access only.
3. **Client churn** — ZIP with HTML + CSS + JS + GrapesJS project JSON. Client self-hosts anywhere. No DB, no backend.

## Block Categories for Websites

| Category | Blocks |
|----------|--------|
| 📐 Сетка | 2-col, 3-col, 4-col, 2:1, empty grid |
| 📝 Текст | Heading H2, Heading H3, Paragraph, Quote, List |
| 🖼 Медиа | Image, Button, Divider, Video (YouTube embed), Map (Google Maps) |
| 📇 Карточки | Single card, 3-card row |
| 🎠 Слайдер | CSS scroll-snap based carousel |

## Demo URL

http://91.132.57.16:8092/
