---
name: better-design
description: "31 brand-grade design themes with OKLCH tokens, WCAG review rules, UI principles, and design system resolution. Use for picking a visual direction, getting exact CSS custom properties, and self-reviewing designs against accessibility and visual-design checklists."
version: 1.0.0
license: MIT
tags: [design, tokens, themes, wcag, review, ui]
---

# Better Design — Design Tokens & Review System

31 brand-grade themes with exact OKLCH/HEX tokens. Use for:
- Picking a visual direction for new projects
- Getting exact CSS custom properties for colors, radii, spacing
- Self-reviewing designs against WCAG and visual-design checklists

## Review Rules (`get-review-rules`)

Before shipping any design, run through this checklist:

### WCAG & Accessibility
1. Body text contrast ≥ 4.5:1 against background
2. Large text (≥18px or bold ≥14px) contrast ≥ 3:1
3. All interactive elements have visible focus states (not `outline: none` without replacement)
4. Touch targets ≥ 44×44px on mobile
5. Forms have visible labels (not placeholder-only)

### Visual Design
1. No more than 2 typefaces (1 display + 1 body, or 1 family in multiple weights)
2. Consistent spacing rhythm (4px or 8px base grid)
3. Max 3-4 hierarchical levels per page
4. Cards only when truly the best affordance — nested cards are always wrong
5. Semantic z-index scale (dropdown→sticky→modal→toast→tooltip), never 999/9999
6. Color alone never conveys information (add icons, underlines, or patterns)
7. No AI-slops: purple gradients, glassmorphism-by-default, fake stats, centered dark hero, Inter+slate-900 default

## Design System Resolution (`resolve-design-system`)

Match project description to the right theme:

| Product Type | Recommended Theme |
|---|---|
| SaaS / B2B tool | Linear, Vercel, Stripe |
| Consumer marketplace | Airbnb, light-marketplace |
| Premium/luxury | Apple, metal-fx-gold, precision-light |
| Developer tool | Vercel, Linear, monochrome-industrial |
| Content/editorial | Notion, editorial-dark, pillow-light |
| Fintech | Stripe, corporate-fintech |
| Dark/gaming | cinematic-dark, vibrant-dark, lumen-dark |
| Nature/outdoor | minimal-light, tactile-minimal, pillow-light |
| Minimal/clean | minimal-light, neutral-monochrome, tactile-minimal |

## Theme Tokens

### Linear (Dark, purple accent)
```
--background: oklch(0.223 0.0183 279.84)
--primary: oklch(0.6317 0.1989 275.24)  /* purple */
```
Use for: developer tools, SaaS dashboards, productivity apps.

### Stripe (Light, purple gradient)
```
--background: oklch(1 0 0)
--primary: oklch(0.5803 0.2335 278.46)  /* signature purple */
```
Use for: fintech, payments, B2B platforms.

### Notion (Light, warm minimal)
```
--background: oklch(1 0 0)
--foreground: oklch(0.292 0.0023 87.46)  /* warm black */
--primary: oklch(0.2044 0 0)  /* near-black */
```
Use for: docs, wikis, content-heavy sites.

### Vercel (Dark, monochrome)
```
--background: oklch(0 0 0)  /* pure black */
--primary: oklch(1 0 0)  /* white */
```
Use for: developer platforms, high-contrast tech brands.

### Apple (Light, blue accent)
```
--background: oklch(0.9751 0.0022 286.36)  /* cool near-white */
--primary: oklch(0.5604 0.1989 257)  /* apple blue */
```
Use for: premium product pages, consumer hardware.

### Airbnb (Light, coral accent)
```
--primary: #FF385C  /* coral red */
--background: #FFFFFF
```
Use for: travel, hospitality, photography-driven sites.

### Additional themes available:
`beam-lib`, `beam-custom`, `cinematic-dark`, `corporate-fintech`, `dark-orange`, `editorial-dark`, `figma`, `glassmorphic-dark`, `inset-dark`, `light-marketplace`, `linear-quality`, `lumen-dark`, `metal-fx-chromatic`, `metal-fx-gold`, `metal-fx-silver`, `midnight-glass`, `minimal-light`, `monochrome-industrial`, `neutral-monochrome`, `pillow-light`, `precision-light`, `supabase`, `tactile-minimal`, `tv-style`, `vibrant-dark`

For any theme's full tokens (radius, spacing, shadows, typography), read `components/<theme>/globals.css` in the better-design repo at `/opt/data/better-design/`.

## UI Principles (`get-ui-principle`)

### Hierarchy
- One primary action per screen
- Visual weight matches importance: largest = most important
- Use type scale (not color) for hierarchy when possible
- White space is hierarchy — more space = more important

### Spacing
- Use a consistent grid (4px or 8px base)
- Related items: 8-16px apart
- Sections: 24-48px apart
- Page-level: 48-80px sections

### Typography
- Body line length: 65-75ch
- Line height: 1.5 for body, 1.2 for headings
- Font pairing: contrast axes (serif+sans, geometric+humanist)
- NEVER two similar fonts together

### Depth
- Flat is the default
- Shadows only when interaction requires affordance
- Max 3 elevation levels
- Shadow color: use the brand ink color at low opacity, never pure black

### Forms
- Labels above inputs (not placeholders)
- Single-column unless fields are genuinely related (first+last name)
- Error states: red border + message below, not just red border
- Success states: confirm the action, not just disappearance

### Motion
- Purpose: clarify state changes, not decorate
- Duration: 150-300ms for micro-interactions, 300-500ms for page transitions
- Easing: ease-out for entering, ease-in for exiting
- Respect `prefers-reduced-motion`

## Pitfalls

- Do not use dark theme for product landing pages unless the brand justifies it
- Do not mix design systems — pick ONE theme and commit
- Do not use OKLCH directly in CSS without a fallback (Safari 15.4+)
- Do not skip WCAG review — contrast failures are the #1 design bug
