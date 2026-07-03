# Lucide Version Compatibility

The CMS project bundles Lucide icons via a local JS file. Two versions are relevant:

- **v1.23.0** — original bundle (IS C license), limited icon set
- **v0.130+** — current deployment (downloaded from CDN for 1200+ icons), API differences

---

## Lucide v0.130+ — current deployment

Downloaded from CDN for the expanded icon set. Differs from v1.23 in **API** and **icon count**.

### 🚨 API break: createIcons() requires explicit params

Unlike v1.23, calling `lucide.createIcons()` with no arguments **throws an error silently**:

```js
// ❌ Throws: "Please provide an icons object" — icons don't render
lucide.createIcons();

// ✅ Correct for v0.130+
lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"});
```

The default `nameAttr` changed from `"data-lucide"` (v1.23) to `"icon-name"` (v0.130+), so `nameAttr` must be explicitly passed.

### How to detect the version

```js
// Check if createIcons needs args:
const fn = lucide.createIcons.toString();
fn.includes('icons:t=el')  // true = v0.130+ (destructuring with defaults)
fn.includes('nameAttr:c=') // true = v0.130+ (configurable nameAttr)

// Check available methods:
Object.keys(lucide).filter(k => typeof lucide[k] === 'function')
// v1.23: ['createIcons', 'toMergedCss', 'replaceElement']
// v0.130: ['createIcons', 'createElement']
```

### Key differences from v1.23

| Feature | v1.23.0 | v0.130+ |
|---------|---------|---------|
| createIcons() | `lucide.createIcons()` | `lucide.createIcons({icons, nameAttr})` |
| nameAttr default | `"data-lucide"` | `"icon-name"` |
| JS access | PascalCase (`lucide.AlertCircle`) | camelCase (`lucide.alertCircle`) |
| data-lucide attr | kebab-case (`alert-circle`) ✓ | kebab-case (`alert-circle`) ✓ |
| Icon count | ~500 icons | ~1200+ icons |
| Modern icons | Missing: `tennis-ball`, `target`, `zap` | Most available |
| Bundle type | UMD | ESM/UMD (both) |
| Available functions | `createIcons`, `toMergedCss`, `replaceElement` | `createIcons`, `createElement` |

### How to download from CDN

```bash
curl -L -o /path/to/js/lucide.min.js \
  "https://cdn.jsdelivr.net/npm/lucide@0.130.0/dist/umd/lucide.min.js"
```

Version 0.130.0 is stable and tested. Later versions (0.400+) may have further API changes.

---

## Lucide v1.23.0 — original bundle

The original CMS bundle uses an old version of Lucide (IS C license).

### Key differences from modern Lucide

| Feature | v1.23.0 (this project) | Modern Lucide (v0.400+) |
|---------|----------------------|------------------------|
| JS access | `lucide.AlertCircle` (PascalCase) | `lucide.alertCircle` (camelCase) |
| data-lucide attr | `alert-circle` (kebab-case) ✓ | `alert-circle` (kebab-case) ✓ |
| Icon count | ~500 icons | ~1200+ icons |
| Modern icons | Missing: `tennis-ball`, `target`, `zap` | Most modern icons available |
| Bundle type | UMD module | ESM/UMD |

### How to check if an icon exists

```js
Object.keys(lucide).some(k => k.toLowerCase() === 'zap')
// → false — zap not available
Object.keys(lucide).some(k => k.toLowerCase() === 'circle')
// → true — circle available
```

### Safe icons (confirmed working)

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
`palette`, `paintbrush`, `wand`, `sparkles`

---

## 🚨 Diagnostic trap: `data-lucide` persists on rendered SVGs

After `lucide.createIcons()` runs, the `<i>` elements are replaced with `<svg>` elements, but the `data-lucide` attribute is **preserved** on the SVGs (both v1.23 and v0.130+):

```html
<!-- Before createIcons: -->
<i data-lucide="check-circle"></i>

<!-- After createIcons (both versions): -->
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

---

## How to use data-lucide

```html
<!-- ✅ Correct for both versions -->
<i data-lucide="check-circle" style="width:18px;height:18px"></i>

<!-- ⚠️ Always use kebab-case in data-lucide -->
```

---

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
