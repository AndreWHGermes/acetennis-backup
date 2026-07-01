# gblocks → gbm-template: Comprehensive Rename Reference

## Naming Convention

| Before | After | Category |
|--------|-------|----------|
| `gblocks` | `gbm-template` | Theme directory, Text Domain, Theme Name |
| `gblocks_` | `gbm_template_` | PHP function prefix, setting IDs |
| `gblocks-` | `gbm-template-` | CSS class/ID prefixes, enqueue handles, JS handles |
| `GBlocks_Customize_Heading_Control` | `GBM_Template_Customize_Heading_Control` | PHP class names |
| `gblocks/card` | `gbm-template/card` | Block name (preserved namespace) |
| `wp-block-gblocks-card` | `wp-block-gbm-template-card` | Block CSS class |
| `gblocks-color-seed` | `gbm-template-color-seed` | Customizer setting slugs |

## Rename Steps (detailed)

### 1. Directory copy
```bash
cp -r themes/gblocks themes/gbm-template
```

### 2. style.css header
```
Theme Name: gblocks → gbm-template
Theme URI: http://underscores.me/ → https://gbm-template.com/
Description: → Gutenberg Business Machine — ...
Text Domain: gblocks → gbm-template
```

### 3. PHP text domain (single quotes)
```bash
find themes/gbm-template -type f \( -name '*.php' -o -name '*.pot' \) \
  -exec sed -i "s/'gblocks'/'gbm-template'/g" {} \;
```

### 4. PHP text domain (double quotes)
```bash
find themes/gbm-template -type f -name '*.php' \
  -exec sed -i 's/"gblocks"/"gbm-template"/g' {} \;
```

### 5. @package annotations
```bash
find themes/gbm-template -type f -name '*.php' \
  -exec sed -i 's/@package gblocks/@package gbm-template/g' {} \;
```

### 6. PHP function prefix
```bash
find themes/gbm-template -type f -name '*.php' \
  -exec sed -i 's/gblocks_/gbm_template_/g' {} \;
```
This catches: function names, action/filter hooks, setting IDs, option names.

### 7. CSS file: dot-prefixed classes
```bash
find themes/gbm-template -type f -name '*.css' \
  -exec sed -i 's/\.gblocks-/\.gbm-template-/g' {} \;
```

### 8. CSS file: ID selectors
```bash
find themes/gbm-template -type f -name '*.css' \
  -exec sed -i 's/#gblocks-/#gbm-template-/g' {} \;
```

### 9. JS files: all gblocks → gbm-template references
```bash
find themes/gbm-template -type f -name '*.js' \
  -exec sed -i 's/gblocks/gbm-template/g' {} \;
```

### 10. PHP enqueue handles
```bash
find themes/gbm-template -type f -name '*.php' \
  -exec sed -i "s/'gblocks-/'gbm-template-/g" {} \;
find themes/gbm-template -type f -name '*.php' \
  -exec sed -i 's/"gblocks-/"gbm-template-/g' {} \;
```

### 11. style-rtl.css
Patch separately — different line endings (Unix \n vs Windows \r\n) and different file structure (by Automattic, not Underscores).

### 12. .pot file
```bash
mv languages/gblocks.pot languages/gbm-template.pot
```
Update Project-Id-Version, Report-Msgid-Bugs-To, X-Domain headers.

### 13. Customizer control class
```php
class GBlocks_Customize_Heading_Control → class GBM_Template_Customize_Heading_Control
```

### 14. Block files (style.css, editor.css, render.php, index.js, block.json)
These contain `wp-block-gblocks-card` and `"name": "gblocks/card"` — hyphens, not underscores, so sed for `gblocks_` does NOT catch them. Rewrite or patch individually.

## Files NOT to touch
- Backup directories (`gblocks_backup_*`) — they're archives
- `before_files.txt` — recording of original paths (cosmetic only)
- `node_modules/` — if present

## Verification

```bash
grep -rn 'gblocks' themes/gbm-template/ | grep -v 'gblocks_backup' | grep -v 'before_files.txt'
# Should return zero matches
```
