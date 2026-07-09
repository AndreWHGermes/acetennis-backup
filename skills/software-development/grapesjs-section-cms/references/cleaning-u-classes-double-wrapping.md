# Cleaning u-* Classes and Double Wrapping in GrapesJS Editor

## Problem

GrapesJS generates unique `u-*` classes (e.g., `u-iko4`, `u-is4u`, `u-icfj-2`) for style changes when `avoidInlineStyle: true` (default). These get saved into section data and persist even after switching to `avoidInlineStyle: false`.

Additionally, if section HTML already contains a `<div class="section-block">`, wrapping it again in `editor.html` creates a nested double wrapper that breaks layout.

## Solution Architecture

### 1. Clean HTML on load — strip u-* classes

```javascript
var cleanHtml = (s.html || '')
  .replace(/\bu-[a-zA-Z0-9-]+\s*/g, ' ')  // u-iko4, u-icfj-2, u-imqiw-2-2
  .replace(/class="\s*"/g, '')               // empty class attr
  .replace(/class="\s+/g, 'class="')         // leading space
  .replace(/\s+"/g, '"')                     // trailing space
  .trim();
```

### 2. Clean CSS — remove rules with u-* selectors

u-* classes can appear in chained selectors like:
- `.u-iko4 { width: 100%; }` (simple)
- `.btn.btn-outline.u-icfj-2 { padding: 8px 0px; }` (chained)
- `.dfgdfg.u-icfj-2 { ... }` (with other classes)

```javascript
var cleanCss = (s.css || '').replace(/[^}]*\.u-[a-zA-Z0-9-]+[^}]*\}/g, '');
```

The regex matches: anything up to `}` that contains `.u-` followed by alphanumeric chars and hyphens. This catches all variants including chained selectors.

### 3. Detect existing section-block to avoid double wrapping

```javascript
var wrapper;
if (cleanHtml.indexOf('class="section-block"') >= 0) {
  wrapper = '<div style="padding:20px">' + cleanHtml + '</div>';
} else {
  wrapper = '<div class="section-block" style="padding:20px">' + cleanHtml + '</div>';
}
```

### 4. component:create handler — catch any remaining u-* classes

```javascript
editor.on('component:create', function(c) {
  var classes = c.getClasses() || [];
  var clean = classes.filter(function(cls) { return cls.indexOf('u-') !== 0; });
  if (clean.length !== classes.length) {
    c.setClasses(clean);
  }
  // ... add traits, etc.
});
```

### 5. Bulk cleanup via sections.php API

When u-* classes have accumulated across ALL sections in `data/sections.json`:

```python
import json, re, requests

def clean_html(html_str):
    result = re.sub(r'\bu-[a-zA-Z0-9-]+\s*', ' ', html_str)
    result = re.sub(r'class="\s*"', '', result)
    result = re.sub(r'class="\s+', 'class="', result)
    result = re.sub(r'\s+"', '"', result)
    result = re.sub(r'\s{2,}', ' ', result)
    return result.strip()

def clean_css(css_str):
    return re.sub(r'[^}]*\.u-[a-zA-Z0-9-]+[^}]*\}', '', css_str)

# For each section in sections.json:
for s in sections:
    payload = {'id': s['id'],
               'html': clean_html(s.get('html', '')),
               'css': clean_css(s.get('css', ''))}
    requests.post('http://host/start/api/sections.php', json=payload)
```

### 6. Verification

```bash
curl -s http://host/start/data/sections.json | python3 -c "
import json, sys, re
data = json.load(sys.stdin)
for s in data:
    u = re.findall(r'u-[a-zA-Z0-9-]{4,}', s.get('html','') + s.get('css',''))
    if u: print(f'⚠️ {s[\"id\"]}: {u[:5]}')
print('Done')
"
```

## Key Insight

`avoidInlineStyle: false` prevents NEW u-* classes from being created for future style changes, but does NOT clean existing ones from saved data. The cleaning must be done explicitly:
1. On the server (sections.json bulk cleanup)
2. In the editor (on load, in component:create)
3. Both — defense in depth
