---
name: word-documents
description: "Create, style, and format .docx business documents (proposals, contracts, invoices, reports) using python-docx. Covers embedded images, styled tables, headers/footers, signature blocks, and branded layouts."
version: 1.0.1
---

# Word Documents (python-docx) Skill

Use this skill whenever the user asks to create a .docx document — commercial proposals (КП), contracts, invoices, delivery acts, payment appendices, reports, or any business document with visual formatting.

## When to use

- User says сделать документ / коммерческое предложение / счёт / договор / акт
- User provides data in text, image, or Excel form and wants a formatted Word output
- User has photos to embed in the document
- Any request for a .docx / Word file with styling beyond plain text

## User Preferences (Андрей — stair builder)

These are hard-won corrections. Follow them for EVERY document:

### Commercial Proposals (КП)
- **NO logo/brand** (LOFT BRO, company name, etc.) — only the raw data from the user's screen
- **NO signature, stamp or ИП реквизиты** (ИНН, ОГРНИП, банк) — these go in contracts/acts only
- **Only contact info**: name + phone number (typically 8 921 408-99-90), no legal entity details
- **Phone format**: 8 XXX XXX-XX-XX in large orange/amber text (14pt+), with a small grey label like консультации и замер
- **Remove zero-cost items** — lines with — ₽ / 0 value should be omitted entirely
- **One A4 page** — compact layout: tight margins (1-1.5cm), 8-9pt table fonts, photos scaled to fit, line spacing reduced, spacers minimized
- **FLAT layout, NO wrapper tables** — content goes directly into `doc` (flat paragraphs + tables). Do NOT place content inside a wrapper table cell. The user explicitly rejected this approach. Wrapper tables break paragraph iteration and make iterative layout adjustments impossible.
- **Photo sizes**: keep them small enough to leave room for tables on the same page. For 2-photo strip: ~6.8-7.5cm each. For main photo (right column): ~6.8-7.5cm.
- **Variants**: use gold badge (single-cell table with B8860B shading) for Вариант №1 — Металл
- **Grand total**: dark navy background (1A1A3A) with gold text (FFC832), 13-14pt

### General Design Rules (КП)
- **Color palette**: dark slate 2C3E50 (headers, bars), amber E67E22 (headings, phone), white FFFFFF (text on dark)
- **Bottom contact bar**: single-cell borderless table with 2C3E50 shading, light grey text C8C8C8, contains Имя | Телефон | Описание (centered, 7-8pt)
- **Table font**: 7.5-8pt for data rows, 9-10pt for subtotal/total rows
- **Row spacing**: line_spacing = Pt(size + 2) for compactness; space_before=0, space_after=0 on table cells
- **No decorative backgrounds**: no circles, geometric shapes — they don't render cleanly in docx
- **Price column**: warm tint FEF5E7
- **Discount column**: green tint E8F8E8
- **Photo sizing iteration loop**: start photos at 8cm wide, if content overflows shrink by 0.5cm and regenerate. Repeat until one page fits. Typical end: main photo 6-6.8cm, strip photos 6.8-7.5cm. Do NOT calculate precise sizes upfront — generate, check, shrink, repeat.

### Contracts & Acts (Договоры, Акты)
- Use LOFT BRO logo (top-left), signature + stamp combined PNG, full ИП реквизиты
- Three separate files: Приложение на оплату, Акт доставки, Акт монтажных работ
- Follow the шаблон structure exactly

### General Preferences
- Proposals first in DOCX; user converts to PDF themselves if needed
- Always present documents as MEDIA: links in Telegram
- After creating, verify structure programmatically (paragraphs, tables, images) before sending

## Quick Reference

| Task | Approach |
|------|----------|
| Create from scratch | python-docx with tables, images, shading |
| Use template | Extract via markitdown, then manipulate |
| Embed images | run.add_picture(path, width=Cm(N)) |
| Colored cells | Oxml shading with w:shd w:fill=hex |
| Signature + stamp | Pre-merged transparent PNG overlaid on footer |

## Dependencies

```bash
uv pip install python-docx
```

Important: scripts must be run with `uv run python3 script.py`.

## Document Setup

### Page Setup (A4)

```python
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.top_margin = Cm(1.5)
section.bottom_margin = Cm(1.5)
section.left_margin = Cm(2)
section.right_margin = Cm(1.5)
```

### Helper Functions

```python
from docx.oxml.ns import nsdecls as nd
from docx.oxml import parse_xml

def shade(cell, color_hex):
    cell._tc.get_or_add_tcPr().append(
        parse_xml(f'<w:shd {nd("w")} w:fill="{color_hex}"/>'))

def noborder(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    b = parse_xml(f'<w:tcBorders {nd("w")}></w:tcBorders>')
    for e in ['top', 'bottom', 'left', 'right']:
        b.append(parse_xml(f'<w:{e} {nd("w")} w:val="nil"/>'))
    tcPr.append(b)

def txt(cell, text, size=10, bold=False, color=None, align=None):
    paras = cell.paragraphs
    p = paras[0] if len(paras) > 0 and paras[0].text == '' else cell.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.name = 'Calibri'
    r.bold = bold
    if color:
        r.font.color.rgb = RGBColor(*color)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
```

## Editing existing DOCX documents

When the user sends an existing DOCX and asks to change values:

### Read the document first

```python
from docx import Document
doc = Document('path/to/file.docx')

# Print all paragraphs
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f'{i}|{p.text}')

# Print all tables
for ti, table in enumerate(doc.tables):
    print(f'Table {ti}:')
    for ri, row in enumerate(table.rows):
        cells = [cell.text for cell in row.cells]
        print(f'  Row {ri}: {cells}')
```

### Modify table cell values

```python
cell = table.rows[row_idx].cells[col_idx]
p = cell.paragraphs[0]
p.clear()
run = p.add_run('23 000')
run.font.size = Pt(11)
```

### IMPORTANT: Always recalculate totals

After changing any numeric value:
1. Sum all affected rows manually in Python
2. Update the ИТОГО/Total cell with the new sum
3. Both changes must be made — user expects both

**Common pattern**: user says "заменить X на Y" in one row. Always:
- Find which row contains the old value
- Update it to the new value
- Recalculate ИТОГО using all rows, including the new value
- Update ИТОГО cell
- Always use `uv run python3 script.py` (system python3 lacks docx)

### Paragraph index trap in existing documents

When reading a DOCX with `doc.paragraphs`, paragraph indices can be surprising:
- The document may have empty paragraphs that don't appear in `p.text.strip()` output
- The visible paragraph numbers (e.g. 1-5) don't match Python indices (0-4)
- **Always use the Python `enumerate()` index**, not the visual numbering

Common mistake: user sees a date on paragraph visually numbered "5" and tries `doc.paragraphs[4]` — but there may be an empty paragraph before it, making the actual index `doc.paragraphs[5]`.

**Safe approach:** 
```python
# First find all paragraphs with relevant content
for i, p in enumerate(doc.paragraphs):
    if 'дата' in p.text.lower() or '2026' in p.text:
        print(f'Index {i}: [{p.text}]')

# Then modify the correct index by matching content, not position
for i, p in enumerate(doc.paragraphs):
    if p.text.strip() == '10.06.2026 г.':
        p.runs[0].text = '12.06.2026 г.'
        break
```

## Pitfalls

- **ModuleNotFoundError: No module named 'docx'** — system python3 doesn't have it. Always use `uv run python3`.
- **`nsdecls("w")` NameError** — if you import nsdecls, alias it to `nd` to avoid name collision in f-strings.
- **Cell first paragraph reuse** — newly created table cells already have one empty paragraph. Check for it and reuse instead of calling add_paragraph.
- **Image too large** — photos > 16cm break within A4 margins. Scale to Cm(16) max.
- **Markitdown fails silently** — verify content programmatically by iterating doc.paragraphs and doc.tables.
- **Gradient/shading on paragraphs** — use single-cell table with shade() as workaround, python-docx doesn't support paragraph backgrounds.
- **Zero-cost items** — if a table item has — ₽ or 0 ₽ value, omit it. User considers it noise.
- **Multiple iteration rounds expected** — КП typically needs 3-5 correction rounds. Save script as .py file, not inline code, so you can patch + rerun quickly.
- **Script storage** — save generation scripts as documents/make_<docname>.py in the project directory.
