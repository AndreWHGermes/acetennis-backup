# HTML→PDF via weasyprint — Reliable Cyrillic Layout

When the deliverable is a **design-forward multi-page PDF** with complex layout (cards, grids, images, tables, colored sections), use HTML+CSS → weasyprint instead of reportlab. Reportlab's `drawString`/`draw_flow_text` requires manual line-wrapping that is fragile for Russian text and easily breaks during iterative edits (text overlaps, sliced headings).

## When to use weasyprint over reportlab

- Multi-page catalogs or commercial proposals with CSS grid/flex layout
- Documents with 3+ images (wood textures, product photos, logos)
- Any document where the user might request design iterations (HTML is easier to tweak than programmatic canvas() calls)
- Documents where text must NOT overlap under any circumstances

## When to STAY with reportlab

- Single-page КП with strict A4 positioning
- Simple tables + header without CSS needs
- DOCX-originated documents (use python-docx → docx_to_pdf via fpdf2 instead)

## Workflow

### 1. Build HTML page

Standard HTML5 + inline or embedded CSS. Use `@page { size: A4; margin: 0; }` for A4 output. Wrap each page in a `<div class="page">` with `page-break-after: always` (except last child).

Key CSS patterns:
```css
@page { size: A4; margin: 0; }
body { margin: 0; font-family: 'DejaVu Sans', sans-serif; }
.page { height: 297mm; width: 210mm; padding: 15mm; box-sizing: border-box; page-break-after: always; }
.page:last-child { page-break-after: auto; }
```

### 2. Verify visually

Open the HTML in browser before converting:
```python
browser_navigate("file:///path/to/catalog.html")
browser_vision(question="Does the text overlap? Are images visible? Layout clean?")
```

### 3. Convert to PDF

```bash
uv run --with weasyprint python3 -c "
from weasyprint import HTML
HTML('catalog.html').write_pdf('output.pdf')
"
```

### 4. Deliver

```python
send_message(target='telegram:CHAT_ID', message='MEDIA:/path/to/output.pdf')
```

⚠️ PDFs > 300KB sometimes time out on first Telegram send. Retry once — second attempt usually succeeds.

## Material swatch images via Pollinations.ai

For product catalogs that need material texture images (wood, stone, fabric):

```bash
curl -s -o texture.jpg \
  "https://image.pollinations.ai/prompt/CLOSE-UP+MACRO+PHOTOGRAPHY+OF+MATERIAL+TEXTURE+DESCRIPTION?model=flux&width=512&height=512&nologo=true"
```

**Rate limit:** 1 request at a time on the same IP. Generate textures sequentially — each takes 30-60 seconds. Prompt must be in English. Model `flux` produces photorealistic results. For wood: specify the species, grain pattern, color, and lighting.

Usage in HTML: `<img src="/absolute/path/to/texture.jpg" style="width:100%;height:110px;object-fit:cover">`

## Logo preparation

Remove white background before embedding:

```bash
uv run --with Pillow python3 -c "
from PIL import Image
img = Image.open('logo.jpg').convert('RGBA')
data = img.getdata()
new = [(r,g,b,0) if r>240 and g>240 and b>240 else (r,g,b,a) for r,g,b,a in data]
img.putdata(new)
img.save('logo.png','PNG')
"
```

## Design reference research (mandatory before visual work)

Before building any client-facing visual document, study 3-7 references:
- Behance: `furniture catalog`, `каталог мебели`, `столярная мастерская`
- Live sites: Grothouse Lumber, Vermont Woods Studios (product presentation)
- Extract: layout patterns, color palettes, typography, photo usage, pricing display

User explicitly rejects untested-first-drafts: "дизайн ещё всё равно плохой ... Найди референсы." — reference study first, then build.
