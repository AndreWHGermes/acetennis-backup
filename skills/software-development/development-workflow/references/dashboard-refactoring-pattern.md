# Dashboard Tab Refactoring Pattern

## When to use
When the user requests a structural audit and reorganization of the Business Machine dashboard (or any large single-file HTML dashboard).

## Approach: surgical patching, not rewrite

The dashboard is a ~2100-line HTML file with inline CSS and JS. Rewriting from scratch risks silent breakage. Use `patch()` for each change:

### Step 1: Audit existing structure
- `browser_navigate` + `browser_snapshot` to see all tabs
- `browser_console` to inspect rendered DOM
- `search_files` on the HTML to find all `tab-` references

### Step 2: Update data.json FIRST
Before touching HTML, merge/restructure the backing data:
- Merge products into projects (add `products` array to each project)
- Create activity feed from project events
- Add missing stages to globalPlan

### Step 3: Apply HTML patches in order
1. **Sidebar** — replace nav items (12→9)
2. **Tab content divs** — replace/remove old tabs, add new ones
3. **Bottom nav + mobile popup** — update labels
4. **TAB_NAMES** — update mapping
5. **switchTab + refreshCurrentTab** — update dispatch
6. **Render functions** — replace old with new (renderProducts→renderSchemas, renderFinance→renderSystem)
7. **Add new features** — activity feed, products-in-projects

### Step 4: Verify balance
After any bulk JS replacement, check brace balance:
```python
opens = js.count('{')
closes = js.count('}')
assert opens == closes, f"Unbalanced: {opens} vs {closes}"
```

### Step 5: Deploy and verify
```bash
cat index.html | sshpass ... "cat > /var/www/dashboard/index.html"
cat data.json | sshpass ... "cat > /var/www/dashboard/data.json"
```
Then: `browser_navigate` → `browser_console` to check `typeof D` and click through all tabs.

## Common pitfalls
- **Unicode surrogates in Python strings** (`\ud83d`) corrupt UTF-8 files. Use the `patch()` tool instead of Python `write()` for files with emoji.
- **Missing closing brace** after patching — one missing `}` makes ALL subsequent JS undefined. Check balance after every bulk replacement.
- **Old tab IDs in mobile popup** — the popup has its own copy of tab names, update it separately.
- **`loadFinanceData` lost its closing `}`** — replacing large sections can drop the closing brace of the preceding function.
