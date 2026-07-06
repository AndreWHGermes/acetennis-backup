---
name: static-multipage-site-builder
description: |-
  Build multi-page static sites from Markdown content using a Python generator.
  Pattern: single-page index.html as template source → build.py extracts header/footer/CSS → generates all pages from Markdown → deploys via SCP to host Caddy.
  Use for: blog + article sites, SEO/geo multi-city sites, service/scenario pages, documentation.
  NOT a design skill — this is the BUILD pipeline after design is done.
tags: [static-site, seo, blog, geo-pages, markdown, build-tool, caddy, deployment, multi-page]
related_skills: [landing-page-design, web-dashboard-development, image-sourcing]
---

# Static Multipage Site Builder

## Overview

Build a full multi-page static site (25+ pages) from:
- **1 source HTML** — the single-page design (`index.html`), used as template
- **Markdown content** — blog articles, service pages, scenario pages
- **JSON data** — cities, team members, any structured data
- **1 Python script** — `build.py` that extracts template, converts Markdown, generates pages, deploys

## Directory structure

```
project/
├── build.py              ← generator script (python3 build.py --deploy)
├── content/
│   ├── blog/             ← articles in Markdown (*.md)
│   │   └── article-slug.md
│   ├── pages/            ← service/scenario/info pages
│   │   ├── price.md
│   │   ├── faq.md
│   │   ├── uslugi/brendirovanie.md
│   │   ├── scenarios/vystavki.md
│   │   └── models/go2-pro.md
│   └── cities.json       ← structured data for geo pages
├── output/               ← generated static HTML (gitignored)
└── ../index.html         ← source of truth for design (outside project dir)
```

## Build pipeline (build.py)

### 1. Template extraction

`extract_template()` reads `index.html` and extracts:
- All `<style>` content → CSS for all pages
- `<header>...</header>` + Mobile Menu → wrapper for every page
- `<footer>...</footer>` → wrapper for every page
- `<script>...</script>` → JS for all pages

**CRITICAL:** The extraction regex must capture BOTH overlay and menu divs:
```python
# ✅ CORRECT — captures two closing divs
r'(<header.*?</header>\s*<!-- Mobile Menu -->.*?</div>\s*</div>\s*)'
# ❌ WRONG — only captures first div
r'(<header.*?</header>\s*<!-- Mobile Menu -->.*?</div>\s*)'
```

**Subpage header:** Replace relative anchors (`href="#section"`) with absolute (`href="/#section"`). Add `class="header scrolled"` so header has dark background on subpages.

### 2. Markdown → HTML converter

Custom converter (no external deps) supporting:
- Headers `#`, `##`, `###`
- Bold `**text**`, italic `*text*`, bold-italic `***text***`
- Links `[text](url)`
- Unordered lists `- item`
- Tables (pipe syntax `| col1 | col2 |`)
- Horizontal rules `---`
- Code blocks ` ``` ... ``` `

**Table rendering — common bug:**
The pipe table regex must handle:
- Header row → `<thead><tr><th>...</th></tr></thead>`
- Separator row (`|---|---|`) — skip
- Data rows → `<tbody><tr><td>...</td></tr></tbody>`

Use line-by-line processing with state tracking (`in_table`, `in_list`, `in_code`) rather than one big regex.

### 3. Page generation

Each page gets:
- `wrap_page(tpl, content_html, title, meta_desc, canonical)` — wraps in full HTML with header/footer/CSS
- All pages share the same design from `index.html`
- Each page has unique `<title>`, `<meta description>`, `<link rel="canonical">`

### 4. Sitemap generation

`sitemap.xml` generated automatically with all URLs and priorities:
- `/` = 1.0
- `/blog/` = 0.8
- `/blog/article/` = 0.6
- `/city/` = 0.7
- `/service-page/` = 0.7

## SEO content structure

### Blog articles
- 5-10 articles with keyword-rich titles
- Frontmatter: `title`, `desc` (meta description)
- Tables with specs, comparisons
- CTA block at bottom linking to booking form

### Service pages (`/uslugi/`, `/scenarios/`, `/models/`)
- Each covers a specific keyword cluster
- Structured with `<h1>`, `<h2>` hierarchy, tables, lists
- Internal links to main site sections

### Geo pages (multi-city)
- Generated from `cities.json`: slug, name, delivery info, features
- Unique `<h1>` per city: "Аренда в [City]"
- Localized content: delivery zones, local venues

## Deployment

### To host Caddy (no PHP required)

```bash
# Clean remote
ssh root@host "rm -rf /var/www/project/*"

# Copy all HTML
scp -r output/. root@host:/var/www/project/

# Fix permissions — CRITICAL
# Caddy returns 404 on files with wrong perms
ssh root@host "chmod -R 644 /var/www/project/ && find /var/www/project/ -type d -exec chmod 755 {} \; && chown -R caddy:caddy /var/www/project/"
```

**Permission pitfalls:**
- Files must be `644` (not `600` or `640`) — Caddy reads as caddy user
- Directories must be `755`
- Owner must be `caddy:caddy`
- After SCP, always check HTTP 200 externally

### Caddyfile vhost

```caddy
http://project.91.132.57.16.nip.io {
    root * /var/www/project
    file_server
}
```

After adding, always format and reload:
```bash
caddy fmt --overwrite /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile
```

## QA protocol (mandatory after any change)

1. **Build** — `python3 build.py`
2. **Deploy** — `python3 build.py --deploy` (or manual scp)
3. **Verify ALL pages** — curl each major path: `/`, `/blog/`, `/price/`, `/spb/`
4. **Check console** — `browser_console()` on blog article page (tables, lists)
5. **Check mobile menu** — `id="mobileMenu"` must exist on subpages
6. **Give link immediately** — `http://server:port/` — don't ask "where to deploy"

## User preferences (this user)

- **After fixes, give link immediately** — don't ask "where to deploy" or "shall I deploy". Just do it and provide the URL.
- **Check everything after changes** — verify with browser, not just curl.
- **Light theme only** — soft gray (#F5F7FA) background, white cards. NO dark/black themes at all — user actively dislikes them.
- **All pages 200** — no 404s, no broken links, no JS errors.

## Real-world example: robotdog project

A complete working example of this pattern exists at `/opt/data/robotdog/`:
- `build.py` — Python generator (extracts template → converts Markdown → generates pages → sitemap)
- `content/` — Markdown pages: pricing, FAQ, blog (5+ articles), service pages (`uslugi/`, `scenarios/`), model pages (`models/`), geo pages (SPb, Moscow, Kazan, etc. from `cities.json`)
- `output/` — generated HTML, deployed via Caddy

This project demonstrates:
- Multi-city geo pages (сгенерированы из JSON)
- Blog articles for SEO
- Service/scenario pages with different keyword clusters
- Common pitfalls: regex extraction of mobile menu, table rendering in custom Markdown parser

Use `cat /opt/data/robotdog/build.py` to reference the pattern. Adapt for new projects: replace `content/` content, update `cities.json`, rebuild.

## Common pitfalls

- **Regex in extract_template** — if `mobileMenu` is missing on subpages, the regex stopped too early. Check it captures both `</div>` closing tags (overlay + menu).
- **Tables showing as raw text** — the md_to_html table parser must run BEFORE paragraph splitting. Use line-by-line processing with state machine.
- **Latin text in generated pages** — when writing f-strings with Russian text in Python, use Cyrillic directly, not transliteration. The build.py will be read by the agent later.
- **`scp output/*` fails** — glob expansion doesn't work in scp with `-r`. Use `output/.` (dot-source) or loop over items.
- **rsync not available** — container may not have rsync. Use `scp -r output/. host:dest/` instead.
- **Subpage JS errors** — all JS elements (`burger`, `mobileMenu`, `mobileOverlay`, `mobileClose`, `header`) must exist on every page. The template extraction must capture them all.
- **Cross-page navigation** — on subpages, section links (`#tariffs`, `#contacts`) must point to `/#tariffs`, not `#tariffs` (which would be empty on a page without that section).
- **Single source of truth** — `index.html` is the ONLY file you edit for design changes. Never edit output HTML directly. Change index.html → rebuild → deploy.
