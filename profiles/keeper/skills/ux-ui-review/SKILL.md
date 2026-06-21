---
name: ux-ui-review
description: UX/UI review checklist for landing pages and web artifacts. Visual quality, color appropriateness, readability, responsiveness, CTA clarity.
version: 1.0.0
tags: [ux, ui, design, review, qa, landing-page]
related_skills:
  - popular-web-designs
  - claude-design
  - communication-modes
triggers:
  - проверь дизайн
  - ux ui
  - review design
  - check the design
  - quality check
  - визуальный контроль
  - перед финалом проверь
---

# UX/UI Review

Systematic visual quality checklist for any web artifact before delivery.

## When to Apply

Run this review BEFORE presenting any new or redesigned page to the user:
- After building a landing page
- After redesigning based on feedback
- After adding photos or changing layout
- User explicitly expects this: "не забудь применить UX UI"

## Review Checklist

### 1. Color Palette Audit
- No pure black backgrounds (use deep navy #0f172a or similar)
- No aggressive purple+red gradients (unless explicitly requested)
- Light theme preferred for event/entertainment sites (white/warm canvas)
- Text is dark gray, not pure black
- 1 primary + 1 secondary accent color max
- Good contrast (WCAG AA minimum)

### 2. Typography Check
- Font family chosen (NOT system defaults)
- Clear hierarchy: H1 → H2 → H3 → body
- Line height generous (1.5-1.7 for body)
- Headings in display font, body in reading font

### 3. Layout & Whitespace
- Generous padding between sections (60px+)
- Card spacing adequate (16-24px gap)
- No overcrowding
- Mobile responsive: single column, reduced padding
- Consistent border-radius throughout

### 4. Images & Media
- All images load (no broken src)
- No placeholder/stub images in final version
- Images high enough quality
- Real photos preferred over stock for authenticity
- Consistent aspect ratios in gallery grids

### 5. Interactive Elements
- All nav links point to real sections
- CTA buttons visible and clickable
- FAQ accordions toggle correctly
- Hover states exist on clickable elements
- Touch targets adequate on mobile (44px minimum)

### 6. Content & Copy
- No placeholder text
- Phone numbers in format: 8 XXX XXX-XX-XX
- Prices formatted consistently
- No duplicate or contradictory info

### 7. Telegram Delivery Check
- Link sent as markdown [text](url) not plain URL
- Screenshot via MEDIA for visual feedback

## Design Iteration Protocol

When user rejects a design:
1. Don't tweak — rethink the approach
2. Load popular-web-designs for relevant templates
3. Research current 2026 design trends
4. Switch palette entirely, not just adjust shades
5. Rebuild the full page with structural changes
6. Run this UX/UI review before presenting again
7. Present with link + screenshot for feedback

## User's Rejection Patterns

| User says | Preferred direction |
|---|---|
| "слишком чёрный" / "много тёмного" | Switch to light theme (white/cream bg, deep navy text) |
| "фиолетовый с красным" | Use blue/teal/orange palette |
| "выглядит дёшево" / "не современно" | Research 2026 trends first |
| "нет фишек" | Add bento grid, glassmorphism, animations |
