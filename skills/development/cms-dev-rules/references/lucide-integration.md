# Lucide Integration for CMS Project

## Version History

| Version | Date | Notes |
|---------|------|-------|
| v1.23.0 | Old | `lucide.createIcons()` — worked without args |
| v0.130.0 | Current | `lucide.createIcons({icons, nameAttr})` — REQUIRES args |

## API Change in v0.130+

In UMD build v0.130.0, `createIcons()` validates that `icons` object is provided:

```javascript
// v0.130+ source:
createIcons({icons = el, nameAttr = "icon-name", attrs = d} = {}) => {
  if (!Object.values(t).length) throw new Error(...)
  const n = document.querySelectorAll(`[${c}]`);  // c = nameAttr
  ...
}
```

Key changes:
- `nameAttr` default: `"icon-name"` (NOT `"data-lucide"`)
- `icons` is validated — empty throws error
- Without args: `createIcons()` → `icons = undefined` → `Object.values(undefined).length` throws

## Correct Usage

### Inline HTML
```html
<i data-lucide="calendar" style="width:14px;height:14px"></i>
```

### JavaScript initialization
```javascript
// Works with data-lucide attribute (v0.130+)
lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"});
```

### PHP-generated JS (inside double-quoted PHP strings)
```php
// CORRECT — PHP outputs: lucide.createIcons({nameAttr:"data-lucide"});
$js = "lucide.createIcons({icons:lucide.icons,nameAttr:\"data-lucide\"});";

// WRONG — PHP outputs: lucide.createIcons({nameAttr:\"data-lucide\"}); ← SYNTAX ERROR
$js = "lucide.createIcons({icons:lucide.icons,nameAttr:\\"data-lucide\"});";
```

## Verification

```javascript
// In browser console:
document.querySelectorAll('[data-lucide]').length;   // должно быть > 0
document.querySelectorAll('svg.lucide').length;        // должно быть == data-lucide count

// Hex check on server (verify NO backslash before quote):
grep -o 'nameAttr[^;]*;' output/index.html | tail -1 | od -c
// Correct: nameAttr:"data-lucide"});       (0x22 = ")
// Broken:  nameAttr:\"data-lucide\"});      (0x5c 0x22 = \")
```

## Adding New Icons to Section/Category

In admin.php, the icon picker modal uses the `ALL_ICONS` array. This array is defined in the inline JS of admin.php. It lists all available lucide icon names. When adding new icons, add the name to this array.

Icons are stored per-section in `data/sections.json` under the `icon` field.
Icons are stored per-category in `data/categories.json` under the `icon` field (if needed).

## Where lucide.js lives

- `/var/www/html/start/output/js/lucide.min.js` — used by generated site (v0.130.0, 206KB)
- `/var/www/html/start/js/lucide.min.js` — used by admin.php (v0.130.0, 206KB)

When updating lucide version, BOTH files must be updated. The build script (`api/build.php`) references `output/js/lucide.min.js`.

## Path Resolution (index.php → output/index.html)

When `index.php` serves `output/index.html`, relative paths like `js/lucide.min.js` resolve incorrectly. `index.php` must rewrite paths:

```php
$content = str_replace('src="js/', 'src="output/js/', $content);
$content = str_replace('src="images/', 'src="output/images/', $content);
$content = str_replace('src="video/', 'src="output/video/', $content);
```

**⚠️ Gotcha with PHP single-quoted strings:**
`str_replace` must use single-quoted PHP strings with LITERAL double-quotes inside:

```php
// CORRECT — matches src="js/ in HTML
$content = str_replace('src="js/', 'src="output/js/', $content);

// WRONG — matches src=\"js/ (with backslash) — NEVER matches
$content = str_replace('src=\"js/', 'src=\"output/js/', $content);  
//   ▲ В одинарных кавычках \" — это слеш + кавычка, не escape!
```
