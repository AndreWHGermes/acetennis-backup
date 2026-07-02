# Lucide v1.23.0 Compatibility

The CMS project bundles Lucide v1.23.0 (IS C license). This is an old version with quirks.

## Key differences from modern Lucide

| Feature | v1.23.0 (this project) | Modern Lucide (v0.400+) |
|---------|----------------------|------------------------|
| JS access | `lucide.AlertCircle` (PascalCase) | `lucide.alertCircle` (camelCase) |
| data-lucide attr | `alert-circle` (kebab-case) ✓ | `alert-circle` (kebab-case) ✓ |
| Icon count | ~500 icons | ~1200+ icons |
| Modern icons | Missing: `tennis-ball`, `target`, `zap` | Most modern icons available |
| Bundle type | UMD module | ESM/UMD |

## How to check if an icon exists

```js
Object.keys(lucide).some(k => k.toLowerCase() === 'zap')
// → false — zap not available
Object.keys(lucide).some(k => k.toLowerCase() === 'circle')
// → true — circle available
```

## Safe icons (confirmed working)

`file-text`, `info`, `check-circle`, `x-circle`, `alert-triangle`, `alert-octagon`, 
`x`, `chevron-right`, `chevron-left`, `chevron-down`, `chevron-up`,
`settings`, `pen`, `pen-tool`, `globe`, `tag`, `save`, `trash-2`, `trash`,
`plus`, `minus`, `search`, `loader`, `refresh-cw`, `refresh-ccw`,
`circle`, `crosshair`, `grid`, `layers`, `star`, `shield`, `flag`,
`compass`, `navigation`, `home`, `menu`, `edit`, `copy`, `clipboard`,
`mail`, `phone`, `map-pin`, `smartphone`, `tablet`, `laptop`,
`arrow-right`, `arrow-left`, `arrow-up`, `arrow-down`,
`image`, `video`, `camera`, `film`, `music`,
`user`, `users`, `award`, `trophy`, `dollar-sign`, `percent`,
`calendar`, `clock`, `bell`, `bookmark`, `heart`, `thumbs-up`,
`external-link`, `link`, `unlock`, `lock`,
`maximize`, `minimize`, `sidebar`, `columns`, `layout`,
`palette`, `paintbrush`, `wand`, `sparkles` (wait — check sparkles)

## 🚨 Diagnostic trap: `data-lucide` persists on rendered SVGs

After `lucide.createIcons()` runs, the `<i>` elements are replaced with `<svg>` elements, but the `data-lucide` attribute is **preserved** on the SVGs:

```html
<!-- Before createIcons: -->
<i data-lucide="check-circle"></i>

<!-- After createIcons: -->
<svg data-lucide="check-circle" class="lucide lucide-check-circle" ...>
  <path d="..."/>
</svg>
```

This means `document.querySelectorAll('[data-lucide]')` returns **both** unrendered `<i>` AND rendered `<svg>` elements — it's NOT a reliable count.

### Correct diagnostic queries

```js
// True unrendered count (broken icons):
document.querySelectorAll('i[data-lucide]').length

// All rendered SVGs:
document.querySelectorAll('svg.lucide').length

// Misleading — includes both rendered AND unrendered:
document.querySelectorAll('[data-lucide]').length  // DON'T USE THIS ALONE

// Check if a specific icon rendered:
document.querySelectorAll('.lucide-check-circle').length
```

If `i[data-lucide]` count is 0 — all icons rendered successfully.

## How to use data-lucide

```html
<!-- ✅ Correct for v1.23.0 -->
<i data-lucide="check-circle" style="width:18px;height:18px"></i>

<!-- ⚠️ This also works but modern Lucide prefers -->
<!-- <i data-lucide="check-circle"></i>  -->
<!-- with CSS width/height -->
```

## Spin animation

Since `loader` icon exists but doesn't animate by itself, add CSS:

```css
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
.spin {
  animation: spin 1s linear infinite;
}
```

Usage:
```html
<i data-lucide="loader" style="width:16px;height:16px" class="spin"></i>
```
