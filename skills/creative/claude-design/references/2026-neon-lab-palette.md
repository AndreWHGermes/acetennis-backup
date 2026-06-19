# 2026 Neon Lab Palette — Light + Colorful Design System

Proven starting point for product landing pages. Saved after the Unitree Go2 Pro robot landing page cycle — user rejected dark/monochrome ("на троечку") and demanded light + colorful + multiple images.

## When to use

- Product landing pages (especially tech/future-facing)
- When user says "не тёмный", "цветной", "яркий", "современный"
- When no brand direction is given — this is the DEFAULT starting point, not dark

## Color Palette

```
Background:    #FAFAFA  (near-white canvas — never pure white)
Surface:       #FFFFFF  (cards/sections)
Primary:       #FF3E6C  (vibrant neon coral/pink)
Secondary:     #7C4DFF  (electric violet)
Accent:        #00E5FF  (cyan-tech glow)
Text:          #1A1A2E  (deep navy, never pure black #000)
Subtext:       #6B7280  (warm gray)
Border:        #E5E7EB  (light gray)
Success:       #00F5A0  (neon mint green)
Warning:       #FFB800  (amber)
```

## Gradients

```
Hero Gradient:  linear-gradient(135deg, #FF3E6C 0%, #7C4DFF 50%, #00E5FF 100%)
Card Glow:      radial-gradient(circle at top left, rgba(124,77,255,0.15), transparent 70%)
Button:         linear-gradient(135deg, #FF3E6C, #7C4DFF)
Footer CTA:     var(--gradient-hero) as full-width block
```

## Typography

```css
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* Headings: Space Grotesk — geometric, futuristic, tight letter-spacing */
/* Body: Manrope — clean geometric sans, highly readable */
h1, h2 { font-family: 'Space Grotesk', monospace; font-weight: 800; letter-spacing: -1px; }
body { font-family: 'Manrope', system-ui, sans-serif; }
```

## Design patterns (2026)

1. **Bento grids** — CSS Grid with mixed spans. 1 large image card + 6 small feature cards. `grid-template-columns: repeat(4, 1fr); grid-auto-rows: 200px;`
2. **Gradient accents only** — buttons, badges, CTA blocks. NEVER gradient backgrounds on body.
3. **Glass header** — `backdrop-filter: blur(20px); background: rgba(255,255,255,0.85);`
4. **Pill badges** — `border-radius: 50px; font-size: 12px; letter-spacing: 2px;` for section labels
5. **Image strip gallery** — 4-8 real product photos in a grid, `object-fit: cover`, hover scale(1.03)
6. **Numbered advantages** — 01-06 with gradient numbers as visual hierarchy
7. **Gradient-border featured card** — `border: 2px solid transparent; background: linear-gradient(white,white) padding-box, var(--gradient-hero) border-box;`

## What to avoid

- Pure black (#000) — use deep navy (#1A1A2E) instead
- Dark backgrounds as default — only for gaming/dev-tools/cinema
- Grey-on-grey — need at least one vibrant accent
- Flat monochrome cards — use subtle shadows and border accents
- Opacity:0 reveal animations without graceful degradation

## Reference sites studied

- Stripe (gradient hero, multi-tone), Figma (light+purple), Apple (cinematic scroll), Linear (bento grid), Vercel (typography), Framer (demo-in-hero)
- GitHub repos: VoltAgent/awesome-design-md (91k ⭐), cruip/tailwind-landing-page-template (4.5k ⭐), nordicgiant2/awesome-landing-page (3.8k ⭐)
- 2026 trends (Wix): Dopamine colors, Bento grids, Tactile maximalism, Exaggerated hierarchy

## Images rule

- ALWAYS use multiple real product photos (6-10), not just one hero image
- Source: official product pages + Wikimedia Commons (CC-licensed event photos)
- Gallery strip shows the product in real contexts — builds trust
- Lazy-load gallery images, eager-load hero image

## Landing page checklist (quick)

- [ ] Competitor research (3-5 sites) done
- [ ] Color palette chosen (light + colorful unless dark justified)
- [ ] 6-10 real product images sourced
- [ ] Pricing visible (transparent pricing = key differentiator)
- [ ] Calculator or interactive element
- [ ] FAQ accordion
- [ ] CTA block with phone + messenger + form
- [ ] SEO: title, description, keywords, canonical, OG tags
- [ ] Mobile responsive (grid→stack on <768px)
- [ ] Verified: 200 OK, no console errors, all images load
