# EXCALIBUR: Windows → Linux migration notes

## BOM stripping

Windows Python files (`.py`) from the Horosheff/EXCALIBUR repo contain UTF-8 BOM (`U+FEFF`) at line 1. Python 3.13 on Linux treats this as a syntax error: `invalid non-printable character U+FEFF`.

**Fix — strip all at once:**
```bash
cd /opt/data/excalibur/scripts
for f in *.py; do
    sed -i '1s/^\xEF\xBB\xBF//' "$f"
done
```

**Verify:**
```bash
python3 -c "
import ast, os
for f in sorted(os.listdir('.')):
    if f.endswith('.py'):
        try:
            with open(f) as fh: ast.parse(fh.read())
        except SyntaxError as e:
            print(f'SYNTAX ERROR: {f}: {e}')
print('All clear')
"
```

## Script adaptation notes

1. **`excalibur_blog_wp_publish.py`** — original uses FTP. Replaced with `excalibur_publish_xmlrpc.py` using XML-RPC.
2. **`excalibur_blog_html_linter.py`** — takes file path directly, NOT `--article-dir`. Usage: `python3 script.py path/to/article.html`
3. **`excalibur_blog_slop_detector.py`** — same: direct file path, not `--article-dir`.
4. **All scripts** depend on each other via relative imports and shared paths. The original expects `.cursor/excalibur-blog-handoff.md` as runtime state — not used in our adaptation.

## WordPress publish

XML-RPC endpoint: `http://localhost/xmlrpc.php`
Credentials: `admin` / `excalibur2026!` (reset 16.06.2026)
Category "Лестницы": id=2
Yoast SEO meta: `_yoast_wpseo_metadesc`, `_yoast_wpseo_title` as custom_fields in wp.newPost

## Tested pipeline (manual)

```bash
ARTICLE="memory/blog/articles/B01-stairs-material"
mkdir -p "$ARTICLE/cover"

# 1. Write article.html (8500-9500 chars text)
# 2. Write article.meta.json

# 3. QA
python3 scripts/excalibur_blog_html_linter.py "$ARTICLE/article.html"
python3 scripts/excalibur_blog_slop_detector.py "$ARTICLE/article.html"

# 4. Publish
python3 scripts/excalibur_publish_xmlrpc.py --article-dir "$ARTICLE" --status publish
```
