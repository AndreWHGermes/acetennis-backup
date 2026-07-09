# CSS Pipeline: GrapesJS Editor → sections.json → build.php → index.html

## Data flow

```
GrapesJS Editor
  │
  │ editor.getHtml() → html field
  │ editor.getCss()  → css field     ← CSS from visual editing
  ▼
save() → POST api/sections.php → sections.json
  │
  ▼
build.php → reads sections.json
  │  collects $sectionCss from ALL sections
  │  injects <style id="section-css"> before </head>
  ▼
index.html
```

## Fix history (2026-07-08)

build.php was ignoring the `css` field from sections.json.
Fix: collect CSS from all sections and inject into <head>.

### Before (broken)
```php
// build.php: no CSS collection at all
$output = str_replace("MCATCOLORS:CAT_COLORS_CSS", $catColorCss, $output);
// → no section CSS in index.html
```

### After (fixed)
```php
// Build section CSS from editor
$sectionCss = "";
foreach ($sections as $s) {
    $css = $s["css"] ?? "";
    if (!empty($css)) {
        $sectionCss .= "/* " . ($s["title"] ?? $s["id"]) . " */\n" . $css . "\n";
    }
}

// ... after all str_replace replacements:
if (!empty($sectionCss)) {
    $output = str_replace("</head>", "<style id=\"section-css\">\n" . $sectionCss . "</style>\n</head>", $output);
}
```

## Verification

```bash
# Check CSS is injected
docker exec cms-php grep 'section-css' /var/www/html/start/index.html

# Check a specific rule from editor
docker exec cms-php grep 'i82mg' /var/www/html/start/index.html

# Full test: save in editor → rebuild → verify CSS survived
# 1. Open editor.html?section=fs-contacts
# 2. Change icon size in GrapesJS → Save
# 3. docker exec cms-php grep 'i82mg' /var/www/html/start/index.html
# 4. Should show: #i82mg{width:24px;} (or whatever size was set)
```

## Critical: two build.php files

| Path | Size | Status | Notes |
|------|------|--------|-------|
| `/var/www/html/start/api/build.php` | ~13 KB | **active** | Uses DQ strings, writes to `../index.html` |
| `/var/www/html/api/build.php` | ~8 KB | legacy | Uses SQ strings, writes to `../output/index.html` |

Always edit `/var/www/html/start/api/build.php`.
