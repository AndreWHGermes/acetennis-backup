# Safe Text Replacement in CRM Codebases

When rebranding or localizing UI text (e.g., "FitClub" → "Тело в балансе", "Teachers" → "Тренеры"), mass `sed` replacements across all HTML/JS/CSS files will BREAK JavaScript if the target string also appears in variable names, function names, or identifiers.

## The danger

**sed is context-blind.** It replaces EVERY occurrence of the literal string, including inside:

- JavaScript variable names: `allTeachers` → `allТренеры` (ReferenceError)
- JavaScript function names: `loadTeachers()` → `loadТренеры()` (ReferenceError)
- CSS class names and selectors
- File paths in href/src attributes  
- API endpoint paths in strings
- JSON keys and localStorage keys
- HTML element IDs

## Safe workflow

### Step 1 — Discover all occurrences FIRST

```bash
# List every file and line that contains the target string
grep -rn "TargetWord" admin/ client/ --include="*.html" --include="*.js" --include="*.css"
```

Analyze each match type:
- **UI text** (HTML content between tags, title, alt) → Safe to replace
- **JS variable/function names** (camelCase before/after) → DANGER — skip or use per-file targeted sed
- **CSS selectors/properties** → DANGER — verify it's not a class or property value
- **File paths** (href="teachers.html", src="...") → SAFE only if the file wasn't renamed
- **API paths** ('/admin/teachers') → DANGER unless the endpoint was also renamed
- **HTML element IDs** (id="teachersList") → DANGER — will break JS references

### Step 2 — Replace in layers, from safe to dangerous

**Layer 1 — UI text only (SAFE):**
```bash
# Replace only inside HTML text content, not in attributes or JS
find . -name "*.html" | xargs sed -i 's/>OldName</>НовоеИмя</g'

# Replace in title tags
find . -name "*.html" | xargs sed -i 's/<title>.*OldName/<title>НовоеИмя/g'
```

**Layer 2 — JS identifiers (USE WITH EXTREME CAUTION):**
```bash
# Only if you manually verified every occurrence
# Rename JS variables separately, one at a time
sed -i 's/allOldName/allNewName/g' file.html
```

**Layer 3 — Everything else** (CSS classes, file paths — only if those were renamed too)

### Step 3 — Verify no broken JS

After replacements, scan for Russian-in-JS-variables:
```bash
# Find any Cyrillic characters that look suspicious in JS context
grep -rn 'all[A-Z]' admin/ client/ --include="*.html" | grep -P '[А-Яа-я]'
grep -rn 'function [a-z][A-Z]' admin/ client/ --include="*.html" | grep -P '[А-Яа-я]'
```

Better yet, check the exact original pattern you replaced:
```bash
# If you replaced "Teachers", verify no JS used "allTeachers" etc.
grep -rn '[a-z]Тренеры\|Тренеры[a-z]' admin/ client/ --include="*.html"
```

## Recommended alternative: targeted per-file edits

Instead of one wild `sed` across all files:
```bash
# 1. List which files actually need the change
grep -rl "OldName" admin/ client/ --include="*.html"

# 2. For each file, manually inspect before editing
# 3. Use sed but scope to specific patterns:
#    - Only replace inside HTML tags (between >...<)
#    - Only replace in plain text, not attributes
#    - Use two-step: first replace UI labels, then separately rename any JS vars you INTEND to rename
```

## The one exception: root-/ booking/- redirect paths

These ARE safe for mass sed because they only appear inside string literals:
```bash
# Safe — redirect URLs only appear as string values
sed -i "s|window.location.href = '/'|window.location.href = '/booking/'|g" *.html
```
(But still verify after: `grep -rn "window.location.href = '/'" ... | grep -v "/booking/"`)

## The "client pages still say Фитнес-клуб" gotcha

When rebranding a previously-built system, some HTML files may have hardcoded `<title>` tags or footer text in a DIFFERENT string than expected:

```html
<!-- Wrong pattern to search for: -->
<title>FitClub CRM — Вход</title>

<!-- Actual leftover pattern (different from anything replaced before): -->
<title>Контакты — Фитнес-клуб</title>
<title>Запись — Фитнес-клуб</title>
```

**Prevention:** After every branding replacement, search for ALL possible variants:
```bash
grep -rn "Фигнес\|Фитнес\|fitness\|Fitness\|Club\|club\|fit" --include="*.html" --include="*.css" --include="*.js" .
```
Yes, include `fitness` even if your project isn't about fitness — the subagent that generated the code may have used it as a generic placeholder.
