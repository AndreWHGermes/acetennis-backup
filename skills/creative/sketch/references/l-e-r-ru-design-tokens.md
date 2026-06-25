# LER-company Design Tokens (l-e-r.ru)

Reference site: robotic dog rental in Moscow. Dark tech-minimalist style.

## Font

- **Golos Text** (Google Fonts: `https://fonts.googleapis.com/css2?family=Golos+Text:wght@400..900`)
- Weights used: 400 (body), 500 (nav links), 600 (buttons), 700 (section labels, prices), 800 (headings)

## Colors

| Token | Value | Usage |
|-------|-------|-------|
| `--bg` | `#000000` | Page background |
| `--accent` | `#70EF35` | Price labels, active/hover states, icons, checkmarks |
| `--text-primary` | `#FFFFFF` | Headings, nav, body text |
| `--text-secondary` | `rgba(255,255,255,0.5-0.6)` | Subtitle, descriptions |
| `--text-muted` | `rgba(255,255,255,0.3-0.4)` | Period text, secondary info |
| `--card-bg` | `rgba(255,255,255,0.03)` | Feature/tariff card backgrounds |
| `--card-border` | `rgba(255,255,255,0.06)` | Card borders |
| `--card-border-hover` | `rgba(112,239,53,0.2-0.4)` | Card border on hover |
| `--accent-subtle` | `rgba(112,239,53,0.1-0.15)` | Icon backgrounds, bubble backgrounds |
| `--btn-primary-bg` | `#70EF35` | Primary CTA button |
| `--btn-primary-text` | `#000000` | Text on primary button |
| `--divider` | `rgba(255,255,255,0.06)` | Section borders, nav borders |

## Layout

| Element | Detail |
|---------|--------|
| Navbar | Flex, space-between: logo left, links center, phone right |
| Max content width | Unconstrained (full-width dark canvas) |
| Section padding desktop | `100px 60px` |
| Section padding mobile | `60px 20px` |
| Grid columns | 3-col for features/tariffs (→ 1-col on mobile) |
| Card border-radius | `24px` |
| Button border-radius | `100px` (pill) |
| Gallery grid | 3-col masonry, 16px gap |
| Hero split | 2-col grid (text left, image right) → 1-col on mobile |

## Special elements

- **Speech bubbles**: absolute-positioned, `backdrop-filter: blur(12px)`, `rgba(255,255,255,0.06)` bg, `1px solid rgba(255,255,255,0.08)` border, `border-radius: 20px`, floating animation (`translateY(-8px)` over 3s, staggered delays)
- **Price badge**: `border: 1px solid rgba(112,239,53,0.3)`, `border-radius: 100px`, `letter-spacing: 2px`, uppercase
- **Popular tariff badge**: absolute `top: -12px`, `left: 50%`, `transform: translateX(-50%)`, green bg, black text, pill shape
- **Hover effects**: cards lift `translateY(-4px)` + border color shift; arrows on speech bubbles (circle with green-tinted bg)
- **Logo icon**: custom SVG — pin/map marker shape filled with green `#70EF35`
