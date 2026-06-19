# Responsive HTML Blocks for Mobile

## Problem

Pillow-generated infographic images (comparison tables, step flows, bar charts) use fonts 9-13pt. On 390px mobile screens these become microscopic — text is unreadable without pinch-zoom.

## Solution

Replace static images with responsive HTML/CSS blocks using inline styles. These:
- Scale naturally on any screen width
- Use 14-18pt fonts (readable without zoom)
- Flex-wrap on mobile (cards stack vertically)
- Work in WordPress post_content (no external CSS needed)

## Patterns

### Pattern 1: Stat Cards

```html
<div style="max-width:700px;margin:25px auto;font-family:-apple-system,BlinkMacSystemFont,sans-serif">
<div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:center">
<div style="flex:1;min-width:150px;background:#eff6ff;border-radius:14px;padding:18px 14px;text-align:center;border:2px solid #bfdbfe">
<div style="font-size:28px;font-weight:800;color:#2563eb">2–4</div>
<div style="font-size:13px;color:#64748b;margin-top:4px">игрока</div>
</div>
<!-- Repeat for each stat card -->
</div></div>
```

### Pattern 2: Step Flow (vertical on mobile)

```html
<div style="max-width:700px;margin:25px auto;font-family:-apple-system,BlinkMacSystemFont,sans-serif">
<div style="display:flex;flex-direction:column;gap:12px">
<div style="display:flex;align-items:flex-start;gap:14px;background:#fff;border-radius:14px;padding:16px 20px;border:2px solid #e2e8f0">
<div style="width:40px;height:40px;border-radius:50%;background:#2563eb;color:#fff;font-size:20px;font-weight:700;line-height:40px;text-align:center;flex-shrink:0">1</div>
<div><div style="font-weight:700;font-size:16px;color:#1e293b">Step title</div>
<div style="font-size:14px;color:#64748b;margin-top:2px">Description</div></div>
</div>
<!-- Repeat for each step -->
</div></div>
```

### Pattern 3: Horizontal Bar Chart

```html
<div style="max-width:700px;margin:30px auto;font-family:-apple-system,BlinkMacSystemFont,sans-serif">
<div style="display:flex;flex-direction:column;gap:14px">
<div style="display:flex;align-items:center;gap:12px">
<div style="width:40%;text-align:right;font-size:14px;font-weight:600;color:#1e293b">Label</div>
<div style="flex:1;background:#e2e8f0;border-radius:8px;height:28px;overflow:hidden">
<div style="width:95%;background:#2563eb;height:100%;border-radius:8px;display:flex;align-items:center;justify-content:flex-end;padding-right:10px">
<span style="color:#fff;font-weight:700;font-size:13px">95%</span></div></div>
</div>
<!-- Repeat for each bar -->
</div></div>
```

### Pattern 4: Pros/Cons Cards

```html
<div style="max-width:700px;margin:25px auto;font-family:-apple-system,BlinkMacSystemFont,sans-serif;display:flex;gap:16px;flex-wrap:wrap">
<div style="flex:1;min-width:280px;background:#f0fdf4;border-radius:16px;padding:20px;border:2px solid #bbf7d0">
<div style="font-size:18px;font-weight:700;color:#059669;margin-bottom:14px">✅ Pros</div>
<div style="font-size:14px;line-height:2.2;color:#1e293b">
<div>Item 1</div>
<div>Item 2</div>
</div></div>
<div style="flex:1;min-width:280px;background:#fef2f2;border-radius:16px;padding:20px;border:2px solid #fecaca">
<div style="font-size:18px;font-weight:700;color:#dc2626;margin-bottom:14px">❌ Cons</div>
<div style="font-size:14px;line-height:2.2;color:#1e293b">
<div>Item 1</div>
<div>Item 2</div>
</div></div>
</div>
```

## When to Use HTML Blocks vs Images

| Use HTML blocks when | Use Pillow images when |
|---|---|
| Comparison tables (pros/cons) | Featured image (шапка) — always Pillow |
| Step-by-step flows | Diargram_gen.py charts (SVG→PNG) — for complex data |
| Bar charts with text labels | Photos/illustrations (Pollinations) |
| Stat cards | — |
| Mobile readability is critical | — |
| Pollinations is broken | — |
