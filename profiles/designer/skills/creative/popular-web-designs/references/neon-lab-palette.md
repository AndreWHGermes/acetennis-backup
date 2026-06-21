# Neon Lab — Custom Design Palette

A vibrant, modern palette used for landing pages and informational sites.
Extracted from robotgo and reused for sablino2026. Works well for Russian-language
event sites, service landing pages, and group info pages.

## CSS Custom Properties

```css
:root {
  --bg: #fafafa;
  --surface: #ffffff;
  --primary: #ff3e6c;      /* neon coral */
  --secondary: #7c4dff;     /* violet */
  --accent: #00e5ff;        /* cyan */
  --text: #1a1a2e;
  --subtext: #6b7280;
  --border: #e5e7eb;
  --green: #00f5a0;
  --amber: #ffb800;
  --radius-lg: 24px;
  --radius-md: 16px;
  --radius-sm: 12px;
  --shadow-card: 0 1px 3px rgba(0,0,0,.04), 0 1px 2px rgba(0,0,0,.06);
  --shadow-hover: 0 4px 24px rgba(124,77,255,.12);
  --gradient-hero: linear-gradient(135deg, #ff3e6c 0%, #7c4dff 50%, #00e5ff 100%);
  --gradient-btn: linear-gradient(135deg, #ff3e6c, #7c4dff);
}
```

## Typography

- **Headings:** `Space Grotesk`, monospace — weight 700-800, letter-spacing -1px
- **Body:** `Manrope`, system-ui sans-serif — weight 400-600
- **Google Fonts link:**
  ```
  https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap
  ```

## Component Patterns

### Header
- Fixed, backdrop-filter: blur(20px), bg rgba(255,255,255,.85)
- Height 64px, border-bottom 1px solid var(--border)

### Hero
- 2-column grid (1fr 1fr), collapses on mobile
- Badge: pill-shaped, gradient background at 10% opacity
- Green pulsing dot for "active" indicator
- Heading uses gradient text via -webkit-background-clip
- CTA buttons: .btn-primary (gradient fill, pill 50px) and .btn-ghost (white bg, border)

### Cards
- White surface, var(--radius-md), var(--shadow-card)
- Hover: translateY(-4px) + var(--shadow-hover)
- Popular/hit card: gradient border via `background: linear-gradient(surface,surface) padding-box, gradient border-box`

### Section headers
- .badge: uppercase 12px, letter-spacing 2px, gradient bg pill
- .section-title: Space Grotesk, clamp(28px,4vw,42px), weight 800
- .section-sub: 17px Manrope, subtext color, max-width for readability

### Timeline
- Vertical line: 2px gradient (secondary → accent → primary)
- Circle markers: 64px, white bg, 2px secondary border, centered time
- Content cards: white surface, radius-md, shadow-card

### CTA Footer
- Full-width gradient block (hero gradient), white text
- White/outline buttons on gradient background

## Extraction Workflow

When the user says "make it like [existing site]", extract the CSS:
1. `browser_navigate` to the reference site
2. `browser_console` with `document.documentElement.outerHTML` to get full source
3. Copy CSS custom properties (`:root { ... }`) and key component styles
4. Adapt to new content, keeping the visual language intact

## Live Reference

The robotgo site at `http://robotgo.91.132.57.16.nip.io:8085/robotgo/` is the
canonical implementation. Navigate there to see all components in context.
