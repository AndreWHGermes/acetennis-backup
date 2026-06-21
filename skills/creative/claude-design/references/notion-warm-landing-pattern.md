# Notion-Style Warm Landing Page Pattern

Proven design pattern from a robot-dog rental landing page (SPB, Unitree Go2). The user rejected two designs (dark cyberpunk, then a template clone of another site) before this one passed all criteria.

## Why it worked

- Light, warm, clean — no black, no purple/red, no dark backgrounds
- Completely unique structure (not a recolor of another site)
- Matched product tone: high-tech but approachable (robot for kids' parties)
- Minimal color — single blue accent (#0075de), everything else warm gray

## Design Tokens

```css
/* Backgrounds */
--bg-primary: #ffffff;
--bg-warm: #f6f5f4;        /* alternating sections */
/* Text */
--text-primary: rgba(0,0,0,.95);  /* never pure #000 */
--text-secondary: #615d59;
--text-muted: #a39e98;
/* Accent */
--blue: #0075de;            /* ONLY saturated color in UI chrome */
--blue-hover: #005bab;
--blue-badge-bg: #f2f9ff;
--blue-badge-text: #097fe8;
/* Borders */
--border: 1px solid rgba(0,0,0,.1);  /* "whisper" weight */
/* Shadows */
--shadow-card: rgba(0,0,0,.04) 0 4px 18px, rgba(0,0,0,.027) 0 2px 8px,
               rgba(0,0,0,.02) 0 .8px 3px, rgba(0,0,0,.01) 0 .2px 1px;
/* Typography */
--font: 'Inter', -apple-system, system-ui, sans-serif;
/* Compressed display: 56px, weight 700, letter-spacing -2.1px, line-height 1.0 */
--font-feature: 'lnum';     /* lining numerals for headings */
/* Radii */
--radius-pill: 9999px;      /* badges only */
--radius-card: 12px;
--radius-btn: 4px;
```

## Structure (order matters — unique composition)

1. **Header** — NOT sticky. Clean, 20px padding. Logo + inline nav links + blue CTA pill.
2. **Hero** — Editorial. Flex row: text left (overline + heading + description + price + CTA row), image right with whisper border. Large hero image with subtle shadow.
3. **Stats row** — 4 centered stat cards. Large numbers (24px, weight 700), labels below.
4. **Tariffs** — 3-column grid. White cards with whisper borders. Center card has blue border + "ХИТ" pill badge. Price in large font (34px, weight 700). Lists with em-dash bullets.
5. **Events** — Warm section (#f6f5f4). 4 centered items with emoji + heading + description.
6. **Features** — White section. Grid of 2 columns, each with blue dot + title + description.
7. **Gallery** — Warm section (#f6f5f4). Horizontal scroll with snap. Images have whisper borders + shadow.
8. **About** — White section. 2-column grid: text card left, photo card right.
9. **FAQ** — Warm section. Accordion with top/bottom whisper borders, rotating arrow.
10. **Contact** — White section. Centered card with shadow, phone number, Telegram CTA.
11. **CTA Banner** — Warm card (#f6f5f4) with centered heading + buttons.
12. **Footer** — Whisper-top-border, logo + two subtitle lines.

## Key Componential Differences from "Generic SaaS"

- **No glassmorphism** — zero `backdrop-filter`, zero `rgba(255,255,255,X)` glass cards
- **No gradient hero** — flat white background with subtle radial decorative circle
- **No thick borders** — every border is `1px solid rgba(0,0,0,.1)`
- **No shadow-heavy cards** — shadows are barely visible (max opacity 0.04)
- **Section alternation**, not section dividers — white → warm white → white → warm white
- **Blue dot bullets** in features, not icons or checkmarks in circles
- **Emoji as icons** — no icon libraries, no SVG sets
- **Pill badges** (9999px) for tags — 4px radius for buttons (asymmetric radii is intentional)

## Anti-Patterns That Failed Before This

1. **Dark cyberpunk (cyan/magenta/gold on #0a0a0f)** — rejected: "не нравится дизайн, не нужно чёрный цвет"
2. **Neon Lab recolor of sablino template** — rejected: "это один и тот же шаблон"
3. **Listing 5 design options** — rejected: "я не знаю давай сам выбери"

## Deployment

Copy HTML + images to `/root/` on host, serve via `python3 -m http.server <PORT> --bind 0.0.0.0`.
Server process runs as `nohup` on host (SSH from container), survives gateway restarts.
