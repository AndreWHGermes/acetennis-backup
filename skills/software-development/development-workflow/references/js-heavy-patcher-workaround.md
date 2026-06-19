# Patch on JS String-Heavy Files — Failure Pattern

## Problem
When patching a `.js` file full of string concatenation (e.g., building HTML templates with `'+...'`), the `patch` tool fails with "Found N matches" or silently misapplies because:

- JS uses quotes inside quotes: `'<div onclick="fn()">'+name+'</div>'`
- The patch tool uses fuzzy matching, but these string literals are nearly identical across multiple lines
- escape sequences (`\n`, `\'`, etc.) differ between the patch string and the actual file content

## Root Cause
The file has dozens of lines like:
```js
'<div class="kn">'+c.name+'</div><div class="km"><span>'+gn(c.responsibleUserId)+'</span>'
```
These lines differ only by variable names (`c.name` vs `c.phone`), making unique matching impossible.

## Solution: Use Python/terminal for JS patching

```python
# Read file into Python
with open('index.js', 'r') as f:
    js = f.read()

# Find-and-replace with Python string operations
js = js.replace(
    'old unique string',
    'new replacement'
)

with open('index.js', 'w') as f:
    f.write(js)
```

## Verification
Always run `node -c index.js` after any patching to catch syntax errors.

## Prevention
When generating JS-heavy HTML with embedded template strings:
1. Write the JS logic as a separate `index.js` file first
2. Build test data as `core-data.js` separately
3. Only combine into single `index.html` for deployment
4. Keep the source `.js` file as the primary editing target
