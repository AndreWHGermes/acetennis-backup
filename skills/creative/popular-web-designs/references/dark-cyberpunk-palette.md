# Dark Cyberpunk — Custom Design Palette

A dark, neon-accented palette for tech/robot/service landing pages.
Counterpart to the light `neon-lab-palette.md`. Same structure (Space Grotesk + Manrope,
pill buttons, gradient hero), but inverted: dark bg with cyan/magenta/gold neon accents.
Used for the ROBO DOG rental site (robodog.html).

## CSS Custom Properties

```css
:root {
  --bg: #0a0a0f;
  --surface: #12121a;
  --surface2: #1a1a26;
  --primary: #00f0ff;       /* neon cyan */
  --secondary: #ff3dff;      /* hot magenta */
  --accent: #ffbb00;         /* warm gold */
  --text: #e8e8f0;
  --subtext: #8888a0;
  --border: #2a2a3a;
  --radius-lg: 24px;
  --radius-md: 16px;
  --radius-sm: 12px;
  --shadow-card: 0 1px 3px rgba(0,0,0,.3), 0 1px 2px rgba(0,0,0,.2);
  --shadow-hover: 0 4px 24px rgba(0,240,255,.15);
  --gradient-hero: linear-gradient(135deg, #00f0ff 0%, #ff3dff 50%, #ffbb00 100%);
  --gradient-btn: linear-gradient(135deg, #00f0ff, #ff3dff);
  --gradient-card: linear-gradient(135deg, rgba(0,240,255,.05), rgba(255,61,255,.05));
}
```

## When to Use This Palette

- **Tech / robot / AI services** — the neon cyan-magenta palette signals future-tech
- **Dark-mode preference** — user specifically wants dark, or the product demands it
- **Service landing pages** — tariffs, features, FAQ, booking — this palette creates a premium feel
- **Event/entertainment** — cyberpunk-themed parties, game tournaments, robot shows

## ⚠️ Pitfall: User May Reject Dark Palettes

This palette was **rejected by the user** (session 2026-06-19) for the ROBO DOG site.
Explicit complaint: "не нужно использовать сильно чёрный цвет не нужно использовать
эти фиолетовые оттенки с красным переливом." User prefers light/white backgrounds for
most projects.

**Before using this palette, validate with the user.** Default to a light variant
(`neon-lab-palette.md` or the терракот/зелёный nature variant from `sablino-new.html`)
unless the user explicitly requests dark/cyberpunk.

The rejection applied even when:
- The palette was NOT pure black (it was #0a0a0f deep navy)
- The magenta was a highlight, not the background
- The site was for a tech/robot product (thematically appropriate)

**Safe alternatives for tech products:**
- Light warm palette: cream base + coral + amber (see DESIGN.md from robot-dog session)
- Notion warm minimalism (see `notion.md` template)
- Stripe light + gradient (see `stripe.md` template)

For nature trips, hikes, outdoor events → use `neon-lab-palette.md` (light, earthy) or the nature variant (terracotta/green/amber from sablino-new.html).

## Typography

Same as Neon Lab — fonts carry across both themes:
- **Headings:** `Space Grotesk`, monospace — weight 700-800, letter-spacing -1px
- **Body:** `Manrope`, system-ui sans-serif — weight 400-600
- **Google Fonts link:**
  ```
  https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap
  ```

## Component Patterns (Dark Variant)

### Header
- Fixed, backdrop-filter: blur(20px), bg rgba(10,10,15,.85)
- Height 56px, border-bottom 1px solid var(--border)
- Logo uses gradient text (.grad class)

### Hero
- 2-column grid (1fr 1fr), collapses on mobile
- Pulldown badge: `linear-gradient(135deg, rgba(0,240,255,.1), rgba(255,61,255,.1))` with 1px cyan border
- Gold pulsing dot instead of green
- Glow sphere behind hero image: `radial-gradient(circle, rgba(0,240,255,.12), rgba(255,61,255,.08), transparent 70%)`
- Price display uses `color: var(--primary)` at 28px Space Grotesk weight 800
- Buttons: .btn-primary (cyan→magenta gradient pill) and .btn-ghost (transparent with border)

### Tariff Cards (3-column grid)
- `background: var(--surface)` with `border: 1px solid var(--border)`
- Gradient line on top via `::before { height:3px; background:var(--gradient-btn); opacity:0 }`
- Hover: opacity:1 on the line, border shifts to `rgba(0,240,255,.3)`
- Hit tag: `position:absolute; top:12px; right:12px; background:var(--accent); color:#000`
- Price: `color: var(--accent)`, 28px Space Grotesk weight 800
- Bullet list: `▸` pseudo-element in var(--primary)
- `.tariff-card.hit` gets `border-color: rgba(255,187,0,.3)`

### Event Grid (4-column)
- `display:grid; grid-template-columns:repeat(4,1fr)` → 2-col on mobile
- Cards: surface bg, border, text-align center
- Hover: border shifts to `rgba(255,61,255,.3)`

### Features Grid (2-column)
- `display:grid; grid-template-columns:repeat(2,1fr)` → 1-col on mobile
- Icon + text layout: `display:flex; align-items:flex-start; gap:12px`
- Surface bg, border, small text

### Gallery Strip (horizontal scroll)
- `display:flex; gap:12px; overflow-x:auto; scroll-snap-type:x mandatory`
- Images/placeholders: 280px wide, 4:3 aspect ratio, scroll-snap-align:start
- Placeholder: `background:var(--gradient-card)` with centered text

### FAQ Accordion
- `.faq-item` — surface bg, border, padding, clickable
- `.faq-item.open .q .arrow { transform:rotate(180deg) }`
- `.faq-item .a` — display:none by default, display:block when .open
- Hover: border shifts to `rgba(0,240,255,.2)`

### Contact Block
- Centered card: max-width 520px, surface bg, border
- Phone number: 28px Space Grotesk, var(--primary), letter-spacing 1px
- CTA button: .btn-primary with gradient

### Stats Row (4-column)
- `display:grid; grid-template-columns:repeat(4,1fr)` → collapses on mobile
- Each stat: surface card with border, centered, stat value in accent color

### CTA Section
- Full-width gradient block (var(--gradient-hero)), white text, centered
- .btn-white: white bg with dark text, pill 50px radius

## Adapting to Other Themes

To make a nature/outdoor variant of the dark theme (e.g. for a night hike):
- Primary → warm amber `#e8a840`
- Secondary → forest green `#3d7a3d`
- Accent → terracotta `#c75b39`
- bg → `#12120e` (warm dark)
- subtext → `#8a7e70` (warm gray)

## Key Differences from Neon Lab Light Theme

| Feature | Neon Lab (Light) | Dark Cyberpunk |
|---------|-----------------|----------------|
| bg | `#fafafa` / `#fdf8f2` | `#0a0a0f` |
| surface | `#ffffff` | `#12121a` |
| primary | coral `#ff3e6c` / terracotta `#c75b39` | cyan `#00f0ff` |
| secondary | violet `#7c4dff` / green `#3d7a3d` | magenta `#ff3dff` |
| accent | cyan `#00e5ff` / amber `#e8a840` | gold `#ffbb00` |
| header bg | rgba(255,255,255,.85) | rgba(10,10,15,.85) |
| shadow hover | rgba(124,77,255,.12) | rgba(0,240,255,.15) |
| glow sphere | rgba(124,77,255,.15) | rgba(0,240,255,.12) |
| stats value | primary/text | cyan/magenta/gold |
| section badge | gradient at 10% | same but with dark palette |
