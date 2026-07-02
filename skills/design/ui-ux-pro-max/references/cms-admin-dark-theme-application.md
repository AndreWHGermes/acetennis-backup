# CMS Admin Dark Theme — Application of UI UX Pro Max Recommendations

## Context

Applied UI UX Pro Max recommendations to a PHP-based CMS (GrapesJS + JSON storage + Apache Docker container) for a tennis school site at `http://91.132.57.16:8093/`.

## Search queries used

```bash
cd /opt/data/ui-ux-pro-max-skill
source .venv/bin/activate
python3 src/ui-ux-pro-max/scripts/search.py "admin dashboard" --domain product -n 5
python3 src/ui-ux-pro-max/scripts/search.py "CMS admin panel" --domain style -n 5
python3 src/ui-ux-pro-max/scripts/search.py "minimalism vibrant block-based" --domain style -n 5
```

## Recommendations received and applied

| Recommendation | Applied to | Result |
|---------------|-----------|--------|
| **Dark theme** (#0F172A bg, #1E293B surface) | admin.css, head.html, editor.html | Consistent dark UI across all CMS pages |
| **Purple accent** (#7C3AED → #A855F7) | All CSS (buttons, borders, hover states) | Brand identity for CMS admin |
| **Emerald secondary** (#10B981 for success) | Build button, toast notifications | Clear action hierarchy |
| **Z-index system** (10, 20, 50, 100) | Global CSS variables | No stacking context bugs |
| **Animations** (0.2s cubic-bezier) | Hover, active, modal open/close, card transitions | Smooth micro-interactions |
| **Focus-visible** outlines | All interactive elements | Accessibility |
| **Reduced motion** media query | All animations | Accessibility |

## What NOT to apply

- **Plus Jakarta Sans font** — Not available as web font everywhere; Inter is a safer equivalent with the same modern feel
- **Completely replacing brand colors** — The tennis school already had brand-green (#82B343) used in some content; kept for green callouts/cards
- **Radical layout changes** — The fullscreen-overlay pattern was already established; kept existing UX pattern

## Deployed files

- `/var/www/html/admin.css` — full dark theme CSS (14KB) with sidebar, cards, modals, animations
- `/var/www/html/index.php` — admin panel with sidebar layout (18KB)
- `/var/www/html/editor.html` — GrapesJS editor with dark theme CSS overrides (19KB)
- `/var/www/html/templates/head.html` — front-end site template with dark theme (16KB)
- `/var/www/html/output/index.html` — rebuilt site (76KB)

## Key dark theme CSS overrides for GrapesJS

```css
.gjs-canvas{background:var(--bg)!important}
.gjs-frame{background:var(--bg)!important}
.gjs-pn-panel{background:var(--surface)!important;border-color:var(--border)!important}
.gjs-pn-btn{color:var(--text2)!important;border-color:var(--border)!important}
.gjs-pn-btn:hover{color:var(--text)!important;background:var(--surface2)!important}
.gjs-blocks-c{background:var(--surface)!important}
.gjs-block{background:var(--bg)!important;border-color:var(--border)!important;color:var(--text)!important}
.gjs-block:hover{border-color:var(--purple)!important}
.gjs-block-label{color:var(--text2)!important}
.gjs-category-title{background:var(--bg)!important;color:var(--text)!important;border-color:var(--border)!important}
.gjs-sm-sector{background:var(--surface)!important;border-color:var(--border)!important}
.gjs-sm-title{background:var(--bg)!important;color:var(--text)!important}
.gjs-sm-label{color:var(--text2)!important}
.gjs-field{background:var(--bg)!important;border-color:var(--border)!important;color:var(--text)!important}
.gjs-field-input{color:var(--text)!important}
.gjs-select option{background:var(--surface)!important;color:var(--text)!important}
.gjs-layer-item{color:var(--text2)!important;border-color:var(--border)!important}
.gjs-layer-name{color:var(--text)!important}
```
