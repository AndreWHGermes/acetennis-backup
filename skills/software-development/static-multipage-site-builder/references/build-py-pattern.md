# build.py pattern — static site generator

## Core algorithm

1. `extract_template()` — reads `index.html`, extracts CSS, header+menu, footer, scripts via regex
2. `wrap_page()` — wraps content in full HTML with template parts
3. `md_to_html()` — converts Markdown to HTML with line-by-line state machine
4. Page builders: `build_blog()`, `build_pages()`, `build_cities()`
5. `build_sitemap()` — generates sitemap.xml
6. `deploy()` — SCPs to host, fixes perms, verifies HTTP 200

## Regex for template extraction

```python
# Captures header + mobile menu (overlay + menu div)
r'(<header.*?</header>\s*<!-- Mobile Menu -->.*?</div>\s*</div>\s*)'

# Captures footer
r'(<footer.*?</footer>)'

# Captures inline CSS
r'<style>(.*?)</style>'
```

## Markdown to HTML state machine

Process line-by-line with state flags (`in_table`, `in_list`, `in_code`):

- Table: pipe rows → `<table><thead><tr><th>..</th></tr></thead><tbody><tr><td>..</td></tr></tbody></table>`
- List: `- item` lines → `<ul><li>..</li></ul>`
- Code: `` ``` `` blocks → `<pre><code>..</code></pre>`
- Headers: `# text` → `<h1>text</h1>` (same for `##` and `###`)
- Bold: `**text**` → `<b>text</b>`
- Italic: `*text*` → `<i>text</i>`
- Links: `[text](url)` → `<a href="url">text</a>`
- Blank line: paragraph break

## Key pitfalls

1. **Tables before paragraphs** — table parsing must happen before paragraph splitting, otherwise pipes get wrapped in `<p>` tags
2. **List items with blank lines** — reset list state on blank lines, flush pending `<ul>`
3. **Escaping in f-strings** — Python f-strings need `{{` and `}}` for literal braces in CSS
4. **Subpage header** — replace `id="header"` with `class="header scrolled"` for dark header background
5. **Canonical URLs** — every page needs unique `<link rel="canonical">` pointing to itself
