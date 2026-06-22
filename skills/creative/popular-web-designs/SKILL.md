---
name: popular-web-designs
description: 54 real design systems (Stripe, Linear, Vercel) as HTML/CSS.
version: 1.0.0
author: Hermes Agent + Teknium (design systems sourced from VoltAgent/awesome-design-md)
license: MIT
tags: [design, css, html, ui, web-development, design-systems, templates]
platforms: [linux, macos, windows]
triggers:
  - build a page that looks like
  - make it look like stripe
  - design like linear
  - vercel style
  - create a UI
  - web design
  - landing page
  - service landing page
  - rental page
  - one-off site
  - temporary site
  - dashboard design
  - website styled like
  - event info page
  - информационный сайт
---

# Popular Web Designs

54 real-world design systems ready for use when generating HTML/CSS. Each template captures a
site's complete visual language: color palette, typography hierarchy, component styles, spacing
system, shadows, responsive behavior, and practical agent prompts with exact CSS values.

## Related design skills

- **`claude-design`** — use for the design *process and taste* (scoping a brief,
  producing variants, verifying a local HTML artifact, avoiding AI-design slop).
  Pair it with this skill when the user wants a thoughtfully-designed page styled
  after a known brand: `claude-design` drives the workflow, this skill supplies
  the visual vocabulary.
- **`design-md`** — use when the deliverable is a formal DESIGN.md token spec
  file, not a rendered artifact.

## Custom Palettes & Patterns (references/)

- **`references/neon-lab-palette.md`** — Light palette (coral+violet+cyan) for Russian-language event sites. CSS custom properties, typography, component patterns, and extraction workflow.
- **`references/dark-cyberpunk-palette.md`** — Dark palette (cyan+magenta+gold) for tech/robot/service landing pages. Inverted counterpart to neon-lab-palette.md — same structure, dark mode. Includes nature variant adaption guide.
- **`references/yandex-maps-iframe.md`** — Yandex Maps widget embedding: single/multi-point
  iframe URL format, marker styles, **⚠️ `?ll=` pitfall** (org pages give map center, not
  coordinates), Overpass API alternative.
- **`references/leaflet-osm-map.md`** — Leaflet.js + OpenStreetMap interactive map:
  numbered markers, popups, connecting route lines, legend. Full control without API keys.
  Use when Yandex iframes are unreliable or you need numbered markers.
- **`references/wikimedia-photo-search.md`** — Finding free-license photos on Wikimedia
  Commons with Cyrillic titles. Python encoding for Unicode file names, rate limiting,
  fallback via Yandex Images.
- **`references/rapid-event-landing.md`** — Layout pattern for temporary event info sites
  (group trips, hikes, parties): clickable modals, 2-col schedule grids, map with markers,
  participants list, photo gallery with zoom.
- **`references/service-landing-pattern.md`** — Layout pattern for service/rental landing
  pages (robot rental, event services, consultancies): tariff cards with hit tag,
  features grid, FAQ accordion, contact block, gallery strip.
- **`references/light-event-design-patterns.md`** — Light-theme design patterns for
  entertainment/event landing pages. User's color preferences, rejected palette patterns,
  design iteration flow (research → rebuild → UX/UI review), font pairing for light sites.
- **`references/competitor-driven-design.md`** — ⚠️ CRITICAL: Methodology for avoiding
  same-template-different-colors. Research competitors FIRST via Scout, create DESIGN.md
  with non-template structural decisions, THEN build. Never reuse the same HTML skeleton
  across projects.

## How to Use

1. Pick a design from the catalog below
2. Load it: `skill_view(name="popular-web-designs", file_path="templates/<site>.md")`
3. Use the design tokens and component specs when generating HTML
4. Pair with the `generative-widgets` skill to serve the result via cloudflared tunnel

Each template includes a **Hermes Implementation Notes** block at the top with:
- CDN font substitute and Google Fonts `<link>` tag (ready to paste)
- CSS font-family stacks for primary and monospace
- Reminders to use `write_file` for HTML creation and `browser_vision` for verification

## HTML Generation Pattern

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Page Title</title>
  <!-- Paste the Google Fonts <link> from the template's Hermes notes -->
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    /* Apply the template's color palette as CSS custom properties */
    :root {
      --color-bg: #ffffff;
      --color-text: #171717;
      --color-accent: #533afd;
      /* ... more from template Section 2 */
    }
    /* Apply typography from template Section 3 */
    body {
      font-family: 'Inter', system-ui, sans-serif;
      color: var(--color-text);
      background: var(--color-bg);
    }
    /* Apply component styles from template Section 4 */
    /* Apply layout from template Section 5 */
    /* Apply shadows from template Section 6 */
  </style>
</head>
<body>
  <!-- Build using component specs from the template -->
</body>
</html>
```

Write the file with `write_file`, serve with the `generative-widgets` workflow (cloudflared tunnel),
and verify the result with `browser_vision` to confirm visual accuracy.

## Deployment (Port Serving)

For temporary/one-off sites that don't need a domain, serve on a port:

**Option A — Inside container:**
```bash
cd /opt/data
python3 -m http.server 8761 --bind 0.0.0.0
```
Then access at `http://<server-ip>:8761/<filename>.html`

**Option B — On the host (SSH) — use when container ports aren't published:**
```bash
# Copy file to host
sshpass -p '<pass>' scp file.html root@<host>:/root/
# Start server on host
sshpass -p '<pass>' ssh root@<host> "cd /root && nohup python3 -m http.server <port> --bind 0.0.0.0 > /dev/null 2>&1 &"
```

**Option C — Via Caddy with nip.io:**
If the host's Caddy proxies `*.nip.io` to the container, serve from container and
access via `http://<name>.<server-ip>.nip.io:<port>/` (e.g. `hermes.91.132.57.16.nip.io:8085`).

Pick a free port (check with `ss -tlnp | grep :PORT`). Avoid ports already mapped
by Docker containers (`docker ps --format '{{.Ports}}'`).

## Font Substitution Reference

Most sites use proprietary fonts unavailable via CDN. Each template maps to a Google Fonts
substitute that preserves the design's character. Common mappings:

| Proprietary Font | CDN Substitute | Character |
|---|---|---|
| Geist / Geist Sans | Geist (on Google Fonts) | Geometric, compressed tracking |
| Geist Mono | Geist Mono (on Google Fonts) | Clean monospace, ligatures |
| sohne-var (Stripe) | Source Sans 3 | Light weight elegance |
| Berkeley Mono | JetBrains Mono | Technical monospace |
| Airbnb Cereal VF | DM Sans | Rounded, friendly geometric |
| Circular (Spotify) | DM Sans | Geometric, warm |
| figmaSans | Inter | Clean humanist |
| Pin Sans (Pinterest) | DM Sans | Friendly, rounded |
| NVIDIA-EMEA | Inter (or Arial system) | Industrial, clean |
| CoinbaseDisplay/Sans | DM Sans | Geometric, trustworthy |
| UberMove | DM Sans | Bold, tight |
| HashiCorp Sans | Inter | Enterprise, neutral |
| waldenburgNormal (Sanity) | Space Grotesk | Geometric, slightly condensed |
| IBM Plex Sans/Mono | IBM Plex Sans/Mono | Available on Google Fonts |
| Rubik (Sentry) | Rubik | Available on Google Fonts |

When a template's CDN font matches the original (Inter, IBM Plex, Rubik, Geist), no
substitution loss occurs. When a substitute is used (DM Sans for Circular, Source Sans 3
for sohne-var), follow the template's weight, size, and letter-spacing values closely —
those carry more visual identity than the specific font face.

## Design Catalog

### AI & Machine Learning

| Template | Site | Style |
|---|---|---|
| `claude.md` | Anthropic Claude | Warm terracotta accent, clean editorial layout |
| `cohere.md` | Cohere | Vibrant gradients, data-rich dashboard aesthetic |
| `elevenlabs.md` | ElevenLabs | Dark cinematic UI, audio-waveform aesthetics |
| `minimax.md` | Minimax | Bold dark interface with neon accents |
| `mistral.ai.md` | Mistral AI | French-engineered minimalism, purple-toned |
| `ollama.md` | Ollama | Terminal-first, monochrome simplicity |
| `opencode.ai.md` | OpenCode AI | Developer-centric dark theme, full monospace |
| `replicate.md` | Replicate | Clean white canvas, code-forward |
| `runwayml.md` | RunwayML | Cinematic dark UI, media-rich layout |
| `together.ai.md` | Together AI | Technical, blueprint-style design |
| `voltagent.md` | VoltAgent | Void-black canvas, emerald accent, terminal-native |
| `x.ai.md` | xAI | Stark monochrome, futuristic minimalism, full monospace |

### Developer Tools & Platforms

| Template | Site | Style |
|---|---|---|
| `cursor.md` | Cursor | Sleek dark interface, gradient accents |
| `expo.md` | Expo | Dark theme, tight letter-spacing, code-centric |
| `linear.app.md` | Linear | Ultra-minimal dark-mode, precise, purple accent |
| `lovable.md` | Lovable | Playful gradients, friendly dev aesthetic |
| `mintlify.md` | Mintlify | Clean, green-accented, reading-optimized |
| `posthog.md` | PostHog | Playful branding, developer-friendly dark UI |
| `raycast.md` | Raycast | Sleek dark chrome, vibrant gradient accents |
| `resend.md` | Resend | Minimal dark theme, monospace accents |
| `sentry.md` | Sentry | Dark dashboard, data-dense, pink-purple accent |
| `supabase.md` | Supabase | Dark emerald theme, code-first developer tool |
| `superhuman.md` | Superhuman | Premium dark UI, keyboard-first, purple glow |
| `vercel.md` | Vercel | Black and white precision, Geist font system |
| `warp.md` | Warp | Dark IDE-like interface, block-based command UI |
| `zapier.md` | Zapier | Warm orange, friendly illustration-driven |

### Infrastructure & Cloud

| Template | Site | Style |
|---|---|---|
| `clickhouse.md` | ClickHouse | Yellow-accented, technical documentation style |
| `composio.md` | Composio | Modern dark with colorful integration icons |
| `hashicorp.md` | HashiCorp | Enterprise-clean, black and white |
| `mongodb.md` | MongoDB | Green leaf branding, developer documentation focus |
| `sanity.md` | Sanity | Red accent, content-first editorial layout |
| `stripe.md` | Stripe | Signature purple gradients, weight-300 elegance |

### Design & Productivity

| Template | Site | Style |
|---|---|---|
| `airtable.md` | Airtable | Colorful, friendly, structured data aesthetic |
| `cal.md` | Cal.com | Clean neutral UI, developer-oriented simplicity |
| `clay.md` | Clay | Organic shapes, soft gradients, art-directed layout |
| `figma.md` | Figma | Vibrant multi-color, playful yet professional |
| `framer.md` | Framer | Bold black and blue, motion-first, design-forward |
| `intercom.md` | Intercom | Friendly blue palette, conversational UI patterns |
| `miro.md` | Miro | Bright yellow accent, infinite canvas aesthetic |
| `notion.md` | Notion | Warm minimalism, serif headings, soft surfaces |
| `pinterest.md` | Pinterest | Red accent, masonry grid, image-first layout |
| `webflow.md` | Webflow | Blue-accented, polished marketing site aesthetic |

### Fintech & Crypto

| Template | Site | Style |
|---|---|---|
| `coinbase.md` | Coinbase | Clean blue identity, trust-focused, institutional feel |
| `kraken.md` | Kraken | Purple-accented dark UI, data-dense dashboards |
| `revolut.md` | Revolut | Sleek dark interface, gradient cards, fintech precision |
| `wise.md` | Wise | Bright green accent, friendly and clear |

### Enterprise & Consumer

| Template | Site | Style |
|---|---|---|
| `airbnb.md` | Airbnb | Warm coral accent, photography-driven, rounded UI |
| `apple.md` | Apple | Premium white space, SF Pro, cinematic imagery |
| `bmw.md` | BMW | Dark premium surfaces, precise engineering aesthetic |
| `ibm.md` | IBM | Carbon design system, structured blue palette |
| `nvidia.md` | NVIDIA | Green-black energy, technical power aesthetic |
| `spacex.md` | SpaceX | Stark black and white, full-bleed imagery, futuristic |
| `spotify.md` | Spotify | Vibrant green on dark, bold type, album-art-driven |
| `uber.md` | Uber | Bold black and white, tight type, urban energy |

## Choosing a Design

Match the design to the content:

- **Developer tools / dashboards:** Linear, Vercel, Supabase, Raycast, Sentry
- **Documentation / content sites:** Mintlify, Notion, Sanity, MongoDB
- **Marketing / landing pages:** Stripe, Framer, Apple, SpaceX
- **Dark mode UIs:** Linear, Cursor, ElevenLabs, Warp, Superhuman
- **Light / clean UIs:** Vercel, Stripe, Notion, Cal.com, Replicate
- **Playful / friendly:** PostHog, Figma, Lovable, Zapier, Miro
- Premium / luxury: Apple, BMW, Stripe, Superhuman, Revolut
- Data-dense / dashboards: Sentry, Kraken, Cohere, ClickHouse
- Monospace / terminal aesthetic: Ollama, OpenCode, x.ai, VoltAgent

## ⚠️ CRITICAL Pitfall: Don't Reuse the Same DOM Template

When building multiple sites for the same user, **never reuse the same HTML skeleton** (header→hero→cards→footer). The user WILL notice and call it out. This is the single most common design rejection reason.

**Symptoms of template reuse:**
- Same section ordering across different projects
- Same grid patterns (3 cards, 2×2 grid, accordion)
- Same nav structure (sticky header, logo left, links right)
- Only colors and text changed between sites

**How to avoid:**
1. **Change the DOM tree structure** — different nesting, different section order
2. **Change the layout pattern** — if last site used a 3-column grid, use an asymmetric cascade this time
3. **Change the hero layout** — if last was text-left/image-right, try centered, or full-bleed, or split-screen
4. **Use competitor research** — study real competitor sites (not design-system templates) for structural inspiration
5. **Vary navigation** — pill-shaped, centered, sticky, non-sticky, sidebar — never the same type twice in a row

**Example from this session:** User rejected a site because it used the same DOM tree as the previous site (саблинские пещеры). The fix was to study 10 real competitor sites via the Scout agent, then build a fundamentally different structure (centered hero with glass backdrop, waterfall pricing, diagonal event cards, deck-of-cards advantages).

### ⚠️ DESIGNER AGENT: обязательная передача контекста

Когда дизайн делегируется агенту Designer через delegate_task — **передавать весь контекст**:
- ❌ Что было отклонено в предыдущих версиях (цвета, темы)
- ✅ Тренды 2026: Dopamine colors, bento grids, glassmorphism, exaggerated typography, gradient mesh backgrounds
- ✅ Светлая тема как дефолт (темная — только для gaming/dev-tools по явному запросу пользователя)
- ✅ Требование уникальной метафоры (не театр, не кино, а Paper Circuit / bento workshop / что-то своё)
- ✅ Полный Scout-отчёт о конкурентах (чтобы дизайнер видел рынок а не абстракцию)

**Без контекста дизайнер выдаст шаблон. Пользователь скажет «а твой дизайнер вообще изучал тренды?»**

## ⚠️ CRITICAL: Light Theme Default

**Dark theme is NOT the safe default for product landing pages.** Users consistently reject dark themes as "lazy AI output", "на троечку", or "черные цвета — ничего не видно".

Dark themes are appropriate ONLY when:
- The product is a developer tool (VS Code, terminal)
- Gaming/entertainment (explicitly dark brand)
- Cinema/film/video production
- User explicitly says "сделай в тёмном стиле"

**In all other cases: LIGHT theme.**

Light theme best practices for 2026:
- Warm cream/paper backgrounds (#faf8f5, #fff8f2) not pure white
- One vibrant accent color (mint-teal #00C9A7, amber #FFD166, coral #FF6B6B)
- Soft gradient mesh backgrounds (not harsh gradients)
- Glassmorphism on select elements (backdrop-filter: blur)
- Exaggerated typography (large headlines, clamp sizing to 5-7rem)
- Bento grid layouts (asymmetric, not equal columns)

## ⚠️ CRITICAL: Template Repetition Anti-Pattern

**DO NOT reuse the same structural skeleton with different colors.** The user expects each
new site to have a DIFFERENT composition — not the same header→hero→cards→footer layout
with swapped palettes. This is the #1 design complaint.

**Signs you're doing it wrong:**
- Same block ordering across sites (header → hero → stats → cards → gallery → about → FAQ → CTA → footer)
- Only CSS variables changed between sites
- User says "это один и тот же шаблон" / "ты только цвета меняешь"

**How to avoid it:**
1. Study real competitor sites first (use Скаут agent) — see how THEY structure THEIR pages
2. Choose a DIFFERENT layout paradigm for each site: editorial vs bento-grid vs waterfall vs cinematic
3. Move the hero image position (centered vs right vs full-bleed vs absent)
4. Vary block ordering — events before pricing, or trust-bar before hero, or video-first
5. Mix card layouts: cascade vs deck vs diagonal vs horizontal-scroll vs 3D-stack
6. If you can map blocks 1:1 between two sites, you've failed

**For quick one-off sites — use the reference patterns:**
- **Trip / event info:** `references/rapid-event-landing.md` + `references/neon-lab-palette.md` (light) or a nature variant
- **Service / rental page:** `references/service-landing-pattern.md` + `references/dark-cyberpunk-palette.md` (dark tech) or `references/neon-lab-palette.md` (light)
- **Map needed:** `references/leaflet-osm-map.md` (Leaflet) or `references/yandex-maps-iframe.md` (Yandex iframe)