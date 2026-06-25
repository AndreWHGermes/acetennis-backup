# Static Multi-page SEO Site Builder (v2)

When a user asks for an SEO/Geo website with blog articles and regional pages — use the **Python static site builder** pattern.

## Why this approach

- **No PHP/Node** on the server — just Caddy file_server
- **Blog from Markdown** — articles as `.md` files, no CMS
- **Geo pages from JSON** — cities data in one file
- **Multi-page categories** — services (`uslugi/`), scenarios (`scenarios/`), models (`models/`), info (`price/`, `faq/`)
- **Template extraction** — the main landing page is the source of truth for design

## Directory structure

```
<project>/
├── build.py                 # Python build script
├── index.html               # SOURCE OF TRUTH for design (extracts CSS + header + footer)
├── content/
│   ├── blog/                # Blog articles (*.md with frontmatter)
│   │   ├── article-slug.md
│   │   └── ...
│   ├── pages/               # Service/scenario/model/info pages
│   │   ├── price.md
│   │   ├── faq.md
│   │   ├── contacts.md
│   │   ├── uslugi/
│   │   │   ├── brendirovanie.md
│   │   │   ├── ozvuchka.md
│   │   │   └── shou-programma.md
│   │   ├── scenarios/
│   │   │   ├── vystavki.md
│   │   │   ├── korporativy.md
│   │   │   └── semki.md
│   │   └── models/
│   │       ├── go2-pro.md
│   │       └── go2-air.md
│   └── cities.json          # Geo pages data
├── output/                  # Generated site (deploy this)
│   ├── index.html           # Copied from ../index.html
│   ├── blog/
│   ├── uslugi/brendirovanie/
│   ├── spb/
│   ├── sitemap.xml
│   └── ...
└── images/                  # Uploaded via admin panel
```

## Build script (build.py) capabilities

### Template extraction
The build.py extracts from `index.html`:
- **CSS** (`<style>` block) — all styles, applied to every page
- **Header** (`<header>` + mobile menu) — navigation, logo, burger
- **Footer** (`<footer>`) — links, contacts, social
- **Scripts** (`<script>`) — burger toggle, lightbox, scroll effects

For subpages, it adds `class="scrolled"` to the header (so it's dark from the start) and converts section links (`#tariffs` → `/#tariffs`).

### Markdown → HTML converter
Full converter supporting:
- **Tables** — pipe tables → `<table>` with `<thead>`+`<tbody>`
- **Images** — `![alt](url)` → `<img>` with lazy loading
- **Headers** — `#`, `##`, `###` → `<h1>`, `<h2>`, `<h3>`
- **Bold/italic** — `**text**`, `*text*`
- **Links** — `[text](url)`
- **Lists** — `- item` → `<ul><li>`
- **Code blocks** — triple backticks → `<pre><code>`
- **Horizontal rules** — `---`

### Page categories

| Source directory | URL pattern | Type |
|---|---|---|
| `content/blog/*.md` | `/blog/slug/` | Blog article |
| `content/pages/price.md` | `/price/` | Info page |
| `content/pages/uslugi/*.md` | `/uslugi/nazvanie/` | Service page |
| `content/pages/scenarios/*.md` | `/scenarios/nazvanie/` | Scenario page |
| `content/pages/models/*.md` | `/models/nazvanie/` | Model page |
| `content/cities.json` | `/gorod/` | Geo page |

### Sitemap generation
Automatically generates `sitemap.xml` with all pages:
- Main page (priority 1.0)
- Blog index (0.8)
- Each article (0.6)
- Each page (0.7)
- Each city (0.7)

## Blog article images

Images are added directly in Markdown. All URLs must be pre-verified (HTTP 200).

```markdown
![alt text](https://example.com/image.jpg)
```

The converter renders images with `width:100%; border-radius:12px; margin:24px 0; loading="lazy"`.

**Image sources to use:**
- Official product photos from manufacturer's site
- Real event photos from existing service providers
- **Pre-verify every URL with curl** — broken images degrade the site

## Navigation updates

When adding new page categories, update both:
1. **Desktop nav** — add link `<a href="/category/">Name</a>`
2. **Mobile nav** — add `<a href="/category/" class="mobile-link">Name</a>`

## Running

```bash
cd /opt/data/<project>/
python3 build.py              # Build only
python3 build.py --deploy     # Build + deploy to server
```

## Deployment

```bash
# Permissions (critical — Caddy 404 otherwise):
chmod 644 index.html && chown caddy:caddy index.html

# On test (no domain) — use port:
echo $'\nhttp://:PORT {\n\troot * /var/www/<project>\n\tfile_server\n}' >> /etc/caddy/Caddyfile
caddy fmt --overwrite /etc/caddy/Caddyfile
caddy reload --config /etc/caddy/Caddyfile

# URL: http://91.132.57.16:PORT/
```

## Mobile QA checklist (mandatory before release)

1. ✅ **Burger menu** — opens AND closes (X button, overlay click, link click)
2. ✅ **Gallery** — scroll-snap horizontal swipe (not just grid)
3. ✅ **Scroll indicators** — centered (`left:0; right:0; align-items:center`, not `left:50%; transform`)
4. ✅ **No JS errors** — especially `getElementById('header')` on subpages
5. ✅ **All images HTTP 200** — curl verify after build
6. ✅ **Tables render as HTML** — not raw pipe text
7. ✅ **Font sizes ≥ 16px** on mobile, line-height ≥ 1.5
8. ✅ **Touch targets ≥ 44×44px** (buttons, links)

## When to use

- User asks for "SEO сайт", "блог", "статьи", "многостраничный сайт", "гео-страницы"
- User wants to write blog articles in simple format (Markdown)
- The site needs regional/geo pages for multiple cities
- The core landing page already exists as HTML

## When NOT to use

- Dynamic content (user login, comments, real-time updates)
- Very large sites (1000+ articles) — use Hugo/11ty
- User explicitly asks for WordPress or a specific CMS

## Common pitfalls

1. **Tables in blog show as raw text** — fix: rewrite md_to_html with proper table parser (split by `\n`, detect `|` rows, check for separator row)
2. **Header has no background on subpages** — fix: on subpages add `class="header scrolled"` and keep `id="header"`
3. **Mobile menu missing on subpages** — fix: template extraction regex must capture BOTH overlay div AND mobile-menu div (`</div>\s*</div>\s*`)
4. **Russian text in transliterated Latin** — always double-check geo-city templates after writing code with cyrillic in string literals
5. **Image color replacement misses rgba()** — after replacing `#HEX`, also replace `rgba(R,G,B,`
