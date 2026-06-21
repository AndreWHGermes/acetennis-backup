---
name: ux-ui-review
description: UX/UI review checklist for landing pages and web artifacts. Visual quality, color appropriateness, readability, responsiveness, CTA clarity.
version: 1.0.0
author: Hermes Agent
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
- After building a landing page / event site
- After redesigning based on feedback
- After adding photos, changing layout, or updating color scheme
- The user explicitly expects this: *"не забудь применить UX UI"*

## Review Checklist

### 1. Color Palette Audit
- [ ] No pure black backgrounds (use deep navy `#0f172a` or similar)
- [ ] No aggressive purple+red gradients (unless explicitly requested)
- [ ] Light theme preferred for event/entertainment sites (white/warm canvas)
- [ ] Text is dark gray, not pure black (#0f172a or similar) — softer on eyes
- [ ] Accent color is cohesive (1 primary + 1 secondary max)
- [ ] No more than 3 colors in the brand palette
- [ ] Sufficient contrast (WCAG AA minimum: 4.5:1 for body text)

### 2. Typography Check
- [ ] Font family chosen (NOT system defaults)
- [ ] Clear hierarchy: H1 → H2 → H3 → body
- [ ] Line height generous enough (1.5-1.7 for body text)
- [ ] Letter-spacing appropriate for font size
- [ ] Headings in display font (Space Grotesk or similar), body in reading font (Inter or similar)

### 3. Layout & Whitespace
- [ ] Generous padding between sections (60px+)
- [ ] Card spacing adequate (16-24px gap)
- [ ] No overcrowding — content has room to breathe
- [ ] Mobile: single column, reduced padding
- [ ] Consistent border-radius throughout (use CSS variables)

### 4. Images & Media
- [ ] All images load (check onerror handlers)
- [ ] No placeholder/stub images in final version
- [ ] Images are high enough quality (not pixelated)
- [ ] Real photos preferred over stock for authenticity
- [ ] Aspect ratios consistent in gallery grids

### 5. Interactive Elements
- [ ] All nav links point to real sections (check href="#...")
- [ ] CTA buttons are clearly visible and clickable
- [ ] FAQ accordions toggle correctly
- [ ] Hover states exist on clickable elements
- [ ] Touch targets adequate on mobile (44px minimum)

### 6. Content & Copy
- [ ] No placeholder/lorem ipsum text
- [ ] Phone numbers in correct format (8 XXX XXX-XX-XX)
- [ ] Prices formatted consistently
- [ ] No duplicate or contradictory information
- [ ] Spelling and grammar checked (Russian)

### 7. Telegram Delivery Check
- [ ] Link sent as markdown `[текст](url)`  (not plain URL, not inline code)
- [ ] If user needs to forward: add bare URL on separate line too
- [ ] Screenshot attached via MEDIA: for visual feedback

## User's Design Preferences (Learn from Rejections)

When the user says "не нравится" about a design, this is a FIRST-CLASS signal. Map the rejection to an updated design rule:

| Rejection Pattern | Preferred Direction |
|---|---|
| "слишком чёрный" / "много тёмного" | Switch to light theme (white/cream bg, deep navy text) |
| "фиолетовый с красным" / "эти оттенки" | Use blue/teal/orange — no purple, no coral-red |
| "выглядит дёшево" / "не современно" | Research current 2026 design trends before redesign |
| "нет фишек" / "обычно" | Add bento grid, glassmorphism, micro-animations, scroll effects |

## Design Iteration Protocol

When user rejects a design:

1. **Don't tweak** — step back and rethink the approach
2. **Load `popular-web-designs`** — find templates that match the style the user wants
3. **Research current trends** — use Scout / web search for 2026 design patterns
4. **Switch palette entirely** — not just adjust shades
5. **Rebuild the full page** — structural changes, not CSS patches
6. **Run this UX/UI review** before presenting again
7. **Present with link + screenshot** for quick feedback
