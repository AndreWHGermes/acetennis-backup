# Mobile Dashboard Metric Cards — Design Patterns (BormoStats Case Study)

> Concrete example from the BormoStats React SPA project (Tailwind v4, Manrope font, teal primary `#1D5E6B`).
> Full DESIGN.md: `/opt/data/bormoStats/design-mobile/DESIGN.md`

## Card Sizing (mobile-first)

| Property | Mobile (<640px) | Tablet (640+) | Desktop (1280+) |
|----------|:---------------:|:-------------:|:---------------:|
| Padding | `p-3` (12px) | `sm:p-4` (16px) | same |
| Min-height | `min-h-[80px]` | `sm:min-h-[96px]` | same |
| Border-radius | `rounded-xl` (12px) | same | same |
| Value font | `text-xl` (20px) | `sm:text-2xl` (24px) | `xl:text-3xl` (30px) |

## Typography

| Element | Class | Size | Weight | Color |
|---------|-------|:----:|:------:|-------|
| Label | `text-[10px] font-semibold tracking-[0.05em] uppercase` | 10px | 600 | `--color-on-surface-variant` |
| Value | `text-xl sm:text-2xl xl:text-3xl font-bold font-mono tabular-nums` | 20→30px | 700 | `--color-on-surface` or accent |
| Subvalue | `text-[11px] leading-normal` | 11px | 400 | `--color-on-surface-variant` |
| Status badge | `text-[11px] font-semibold` | 11px | 600 | success/error container |

## Card States

- **Default**: `bg-[var(--color-surface)] border border-[var(--color-outline-variant)] shadow-sm`
- **Hover**: `hover:bg-[var(--color-surface-container-low)] hover:border-[var(--color-outline)]`
- **Active/Tap**: `active:scale-[0.98]`
- **Entrance animation**: 0.25s easeOut (opacity 0→1, y 8→0)

## Status Chip (HEALTH / READY)

```
inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-semibold border
    ✓ → border-[--color-success]/30 bg-[--color-success-container] text-[--color-success] + green dot
    ✗ → border-[--color-error]/30   bg-[--color-error-container]   text-[--color-error]   + red dot
```

## Info Modal (i button)

- Backdrop: `bg-black/50`, fixed inset-0 z-50
- Modal: `bg-[var(--color-surface)] rounded-2xl shadow-xl border border-[--outline-variant]/50`
- Width: `w-full max-w-xs` (320px max)
- Padding: `p-5`
- Animation: scale 0.92→1, opacity, custom ease `[0.16, 1, 0.3, 1]`, 0.2s

## Grid Layout

```jsx
<div className="grid grid-cols-2 sm:grid-cols-4 xl:grid-cols-6 gap-2 sm:gap-3">
  {/* All cards same height via flex flex-col + flex-1 */}
</div>
```

## Common Pitfalls

1. **24px on mobile is too large** for 2-column dashboard metric cards. Always step down on mobile.
2. **Number fonts matter** — use tabular-nums + monospace so digits don't jitter when values change.
3. **Don't use col-span-2** on mobile cards — it breaks the 2-column symmetry.
4. **Info modal background must contrast** with backdrop — use surface (white), not surface-container (grey).
5. **Every card needs hover state** — even "read-only" info cards should subtly react.
