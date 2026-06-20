---
name: document-generation
description: "Generate and edit .docx business documents and design-forward PDF commercial proposals. Covers contracts, payment appendices, delivery/installation acts, additional agreements, commercial proposals (КП), invoices, reports, and multi-page visual PDFs with material swatches and infographics. Includes logo extraction and background removal."
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
---

# Document Generation (.docx)

## Overview

Generate professional `.docx` documents for contractors/ИП: payment appendices, delivery acts, installation acts, additional agreements — all with:

- Logo extracted from a reference template PDF
- Full contractor bank details (INN, OGRNIP, bank account, BIK, phone, email)
- Client details
- Signature table with signature lines ("_____________ / Имя /")
- Contract reference (number + date)
- Matching the visual style of a provided template PDF

## Prerequisites

```bash
uv pip install python-docx pymupdf
```

## Workflow

### Step 1: Extract Template Properties from PDF

Use `pymupdf` to extract the text and images from the reference template:

```python
import fitz
doc = fitz.open("template.pdf")
page = doc[0]

# Get full text
text = page.get_text()

# Get images (logo, stamps)
images = page.get_images(full=True)
for idx, img in enumerate(images):
    xref = img[0]
    base = doc.extract_image(xref)
    ext = base['ext']
    with open(f'logo.{ext}', 'wb') as f:
        f.write(base['image'])
    print(f'Image {idx}: {ext}, {base["width"]}x{base["height"]}')
```

The first image (index 0) is typically the stamp/seal — the last one is typically the logo. Check with `vision_analyze` to confirm which is which.

### Step 2: Identify Key Visual Elements

From the reference template, document:
- **Logo position** (top-left, typically 3.5-4.5cm wide)
- **Contractor info position** (top-right: city, INN, company short name)
- **Title format** (centered, bold, 14pt)
- **Body text** (Calibri or similar sans-serif, 10-11pt)
- **Itemization format** (tables with specific column widths)
- **Signature table** (2-column grid: Client left, Contractor right)
- **Bank details format** (r/s, bank name, k/s, BIK)
- **Signature line format** ("_____________ / Initials.Surname /")

### Step 3: Build Document with python-docx

```python
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def add_header_table(doc, logo_path, contractor_data):
    """Add logo + contractor info header matching template."""
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Left cell: logo
    left_cell = table.cell(0, 0)
    p = left_cell.paragraphs[0]
    run = p.add_run()
    run.add_picture(logo_path, width=Cm(4.5))
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Right cell: contractor info (city, INN, company name)
    right_cell = table.cell(0, 1)
    p = right_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(f"г. Санкт-Петербург\nИНН: {contractor['inn']}\n{contractor['short_name']}")
    run.font.size = Pt(10)
    run.font.name = "Calibri"


def set_signature_table(doc, client_name, contractor):
    """Add 2-column signature table matching template format."""
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # Left column: Client
    left = table.cell(0, 0)
    set_cell(left, "ЗАКАЗЧИК:", bold=True)
    set_cell(left, f"\n{client_name}\nТелефон: ...\n\n\n_____________ / ... /")

    # Right column: Contractor
    right = table.cell(0, 1)
    set_cell(right, "ПОДРЯДЧИК:", bold=True)
    text = (
        f"\n{contractor['full_name']}"
        f"\nИНН: {contractor['inn']}"
        f"\nОГРНИП: {contractor['ogrnip']}"
        f"\nр/с: {contractor['rs']}"
        f"\nв {contractor['bank_name']}"
        f"\nк/с: {contractor['ks']}"
        f"\nБИК: {contractor['bik']}"
        f"\nТел: {contractor['phone']}"
        f"\nEmail: {contractor['email']}"
        f"\n\n\n_____________ / {contractor['director']} /"
    )
    for line in text.split('\n'):
        p = right.paragraphs[0]
        run = p.add_run(line + "\n")
        run.font.size = Pt(9)
        run.font.name = "Calibri"


def set_cell(cell, text, bold=False, size=10, alignment=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = "Calibri"
    p.alignment = alignment
```

### Step 4: Build Items Table

For documents that need a line-item breakdown:

```python
items = [
    ("№", "Наименование работ/изделий", "Сумма (руб.)"),
    ("1", "Остаток за лестницы по договору №167 от 14.04.2025 г.", "40 000"),
    ("2", "Лестница 1-2 (подсветка)", "38 400"),
    ("", "ИТОГО к оплате:", "78 400"),
]

table = doc.add_table(rows=len(items), cols=3)
table.style = 'Table Grid'
for i, row_data in enumerate(items):
    for j, cell_text in enumerate(row_data):
        cell = table.cell(i, j)
        bold = (i == 0 or i == len(items) - 1)
        align = WD_ALIGN_PARAGRAPH.CENTER if j in (0, len(row_data)-1) else WD_ALIGN_PARAGRAPH.LEFT
        set_cell(cell, cell_text, bold=bold, size=10, alignment=align)
```

### Editing Existing .docx Documents (Paragraph Text Replacement)

When the user asks to change words throughout a document (e.g., "топорики" → "плинтуса"):

```python
from docx import Document
doc = Document('file.docx')
for p in doc.paragraphs:
    for run in p.runs:
        if 'old_word' in run.text.lower():
            run.text = run.text.replace('old_word', 'new_word')
            run.text = run.text.replace('Old_Word', 'New_Word')
# Also check tables
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for run in p.runs:
                    if 'old_word' in run.text.lower():
                        run.text = run.text.replace(...)
doc.save('file.docx')
```

**Critical**: python-docx splits text into runs. A single word might be split across multiple runs. For simple replacements, iterating all runs works. For complex replacements, rebuild the paragraph text.

### Additional Agreement (Дополнительное соглашение) — two subtypes

**Subtype A: Additional Work Order (доп. работы / комплектация)**

Used when adding extra services to an existing contract. This is the most common subtype for Андрей's business.

Structure:
- Title: "Дополнительное соглашение" (centered, 14pt bold)
- Subtitle: "К договору № X от ДД.ММ.ГГГГ г."
- Date: "Дата подписания: «ДД» ММ ГГГГ г."
- Parties: Исполнитель + Заказчик — full passport data inline
- Subject header: bold, 12pt (e.g., "Комплектация — плинтуса дубовые, нащельники дубовые, обшивка столбов:")
- **Flexible items list**:
  - Regular lines → `1)`, `2)`, ... auto-numbered
  - Empty strings `""` → blank separator line
  - Lines starting with `—` or `Итого` → bold, no number (section headers and subtotals)
- Total: "Итого с учетом скидки: XXX XXX руб. (сумма прописью рублей)"
- Payment schedule: labels + amounts + amounts in words. Can be split into stages (1-й этап, 2-й этап, Обшивка столбов, etc.)
- Signature table: 2-column (Заказчик / Исполнитель), grid borders

**Consolidated agreements**: Multiple work items can be combined into one document with separate sections and subtotals. Each section gets its own `— Заголовок —` and `Итого по разделу:`. Payment stages can reference specific sections.

**Generator**: `scripts/make_dopsogl.py`. Usage:
```bash
uv run python3 make_dopsogl.py [data.json]
```
Or fill the DATA dict directly and run. See script header for item formatting rules.

```python
from docx import Document

doc = Document('input.docx')

# Find the correct table and cell
table = doc.tables[1]  # 0-indexed: 0 = header table, 1 = items table
cell = table.rows[1].cells[2]  # row=index 1 (item 1), cell=index 2 (price column)

# Clear existing content and set new value
for p in cell.paragraphs:
    for run in p.runs:
        run.text = ''
p = cell.paragraphs[0]
p.clear()
run = p.add_run('23 000')
run.font.size = Pt(11)

# Recalculate totals if needed
new_rows = []
for ri, row in enumerate(table.rows):
    if ri == 0: continue  # skip header
    cells = [c.text for c in row.cells]
    if 'ИТОГО' in cells[1]:
        # Recalculate: sum all other rows, update last cell
        total = sum(...)
        cell_total = row.cells[2]
        # clear and set new total
        ...
        break

doc.save('output.docx')
```

**Critical notes for table editing:**
- `doc.tables` is 0-indexed — enumerate to find the right one
- Each row is `table.rows[ri]`, cells are `row.cells[ci]`
- To clear a cell: iterate `cell.paragraphs` and clear each run, then `p.clear()` on the first paragraph
- After editing, always recalculate totals and update the summary row
- Thousand separator format: Russian uses space `105 400`, not comma
- Date format: Russian `12.06.2026 г.` with period separators and `г.` suffix

### Step 5: Common Document Types

#### Payment Appendix (Приложение на оплату)
- Title: "ПРИЛОЖЕНИЕ НА ОПЛАТУ"
- Subtitle: "к договору №X от ДАТА г."
- Intro: definition of parties
- Items table with amounts
- Total line (bold)
- Statement: "Настоящая сумма является оставшейся частью оплаты по договору..."
- Date line on right
- Signature table

#### Delivery Act (Акт доставки готовых изделий)
- Title: "АКТ ДОСТАВКИ ГОТОВЫХ ИЗДЕЛИЙ"
- Location + date on right
- Intro: parties + delivery statement
- Items table (№, Наименование изделия, Кол-во, Примечание)
- Acceptance statement: "Изделия доставлены в полном объёме, без видимых повреждений..."
- Signature table

#### Installation Act (Акт выполненных монтажных работ)
- Title: "АКТ ВЫПОЛНЕННЫХ МОНТАЖНЫХ РАБОТ"
- Same format as delivery act
- Items table with amounts
- Statement: "Монтажные работы выполнены в полном объёме..."
- Signature table
- "М.П." at bottom

#### Additional Agreement (Дополнительное соглашение) — two subtypes

**Subtype A: Additional Work Order (доп. работы)**

Used when adding extra services to an existing contract (e.g., glass railings added to a staircase contract). This is the most common subtype for Андрей's business.

Structure:
- Title: "Дополнительное соглашение" (centered, 14pt bold)
- Subtitle: "К договору № X от ДД.ММ.ГГГГ г."
- Date: "Дата подписания: «ДД» ММ ГГГГ г."
- Parties: Исполнитель + Заказчик — full passport data inline (ФИО, дата рождения, паспорт, кем выдан, телефон)
- Subject header: bold, 12pt (e.g., "Ограждение стекло триплекс 6+6 прозрачное отбеленное:")
- Numbered items: `1)`, `2)`, ... `9)` — simple paragraphs, no table, no prices
- Total: "Итого с учетом скидки: XXX XXX руб. (сумма прописью рублей)"
- Payment schedule: labels + amounts + amounts in words
- Signature table: 2-column (Заказчик / Исполнитель), grid borders, "_____________ / Фамилия И.О. /"

Generator script: `scripts/make_dopsogl.py` — fill DATA dict, run with `uv run python3`.

**Subtype B: Legal Amendment (изменение условий)**
#### Additional Agreement (Дополнительное соглашение)
- Title: "Дополнительное соглашение к договору №X от ДАТА г."
- Preambule: definition of parties
- "1. Изменить пункт договора ... и читать его в следующей редакции:"
- Items with Roman numerals (I, II, III, IV)
- Pricing: subtotal → discount → total with discount
- "2. Остальные условия Договора..."
- "3. Настоящее Дополнительное соглашение составлено в 2-х экземплярах..."
- Signature table with full passport data for client

**Reusable generator**: `scripts/make_dopsogl.py` — fill DATA dict (or pass JSON), run `uv run python3`. Handles flexible item numbering (regular/header/separator/subtotal), multi-stage payments, blank client fields by default. For one-off additions (payment notes, bank details), edit the generated .docx directly with the pattern above.

## PDF Conversion (without LibreOffice)

When the user asks to convert a .docx to PDF and LibreOffice is not installed:

```bash
uv run --with python-docx --with fpdf2 python3 \
  /opt/data/skills/software-development/document-generation/scripts/docx_to_pdf.py \
  input.docx [output.pdf]
```

The script uses `fpdf2` + DejaVu fonts. It preserves bold, centering, font sizing, blank-line separators, and adds a 2-column signature table. Requires `fonts-dejavu-core` package (usually pre-installed on Debian/Ubuntu).

### Manual PDF approach — fpdf2 (⚠️ may fail on long Cyrillic texts)

For one-off documents, build with `fpdf2` — see `scripts/docx_to_pdf.py` for the pattern. Key requirements:
- `fpdf2` with `add_font()` for DejaVu (Cyrillic support)
- `multi_cell()` for auto-wrapping Russian text
- Signature table built with `cell()` + borders

**⚠️ fpdf2 bug:** `multi_cell` with DejaVu on Russian texts longer than ~200 characters throws `FPDFException: Not enough horizontal space`. Observed on fpdf2 v2.7.9 through v2.8.1. Do NOT debug font config — switch to reportlab (below).

## LOFT BRO Design System — v2.1 Final (user-approved, June 2026)

Full design system, color palette, table rules, anti-patterns, and Scout+Designer collaboration pattern documented in `references/loftbro-cp-design-system.md`. Key lessons:

- **Border rule is user-driven:** default horizontal-only 0.5px. When user says «добавь линии/обведи границы» → switch to 1px #D5D5D5 full grid on every cell. Do not argue.
- **Single A4 page is mandatory** unless user explicitly asks for multi-page. Remove features section, compress paddings, kill page-breaks.
- **Scout+Designer pipeline** (research 5-7 premium brands → structured report → full rewrite, not patch) produces «пятёрки». Skipping it yields «четвёрки».
- **Cryptic abbreviations in circles** (Ц,Р,К,М,Л) are banned — user called them «нелогичные». Use text labels with accent dots or remove section entirely.

## Design-Forward PDF: Typst (⭐ RECOMMENDED)

**Typst** (typst/typst, ⭐54k) — современный язык разметки для вёрстки. Даёт издательское качество PDF: кернинг, переносы, таблицы без наложений. Проще LaTeX, быстрее компиляция. Идеален для коммерческих предложений и прайс-листов.

### Установка (portable, без прав root)

```bash
curl -fsSL https://github.com/typst/typst/releases/latest/download/typst-x86_64-unknown-linux-musl.tar.xz -o /tmp/typst.tar.xz
cd /tmp && tar xf typst.tar.xz
# Бинарник: /tmp/typst-x86_64-unknown-linux-musl/typst
```

### Компиляция

```bash
/путь/typst compile шаблон.typ выход.pdf --font-path /usr/share/fonts/truetype/dejavu
```

Кириллица требует DejaVu шрифтов. Изображения — относительно .typ файла.

### Базовый шаблон

```typst
#set page(paper: "a4", margin: (top: 1.5cm, bottom: 1.5cm, left: 1.8cm, right: 1.8cm))
#set text(font: "DejaVu Sans", size: 10pt, lang: "ru")

#let dark = rgb("#3D2B1F")
#let amber = rgb("#C4956A")
#let hdr(v) = table.cell(fill: dark)[#text(fill: white, weight: "bold", v)]

#table(
  columns: (auto, 2cm, 3cm),
  stroke: 0.5pt + rgb("#EDE5DA"),
  inset: 7pt,
  hdr[*Порода*], hdr[*Толщина*], hdr[*Цена*],
  [Дуб], [40 мм], [4 100 – 7 500 ₽],
  [Ясень], [40 мм], [3 000 – 5 200 ₽],
)
```

### Когда Typst, когда WeasyPrint

| Критерий | Typst | WeasyPrint |
|---|---|---|
| Таблицы, прайс-листы, КП | ✅ Идеально | ✅ Хорошо |
| Сложные сетки, карточки, гриды | 🟡 Ограничено | ✅ CSS Grid/Flexbox |
| Качество типографики | ✅ Издательское | 🟡 Браузерное |
| Простота шаблона | ✅ 4 КБ, читаемый | 🟡 HTML+CSS |
| Изображения, фото | ✅ | ✅ |

**Правило:** для документов, где главное — таблицы и текст (прайс-листы, КП, счета) → Typst. Для сложных визуальных макетов с карточками и сетками → WeasyPrint.

Готовый шаблон КП на Typst: `templates/podokonniki-cp.typ`. Готовый HTML-шаблон: `templates/catalog-weasyprint.html`.

When the user asks for a visually rich, client-facing commercial proposal (not a contract, not a one-page КП) — e.g. a product catalog with materials, finishes, and pricing — use reportlab to build a multi-page A4 PDF.

Full recipe + patterns in `references/design-cp-reportlab.md`. Quick start:

```bash
uv run --with reportlab python3 make_cp.py
```

Key patterns: wood/material swatch cards, paint-type info cards, color-coded price tables, numbered step circles, CTA boxes with logo. See reference for code snippets and design rules. Never use fpdf2 for this — it fails on Cyrillic texts >200 chars (see Pitfalls).

### HTML+WeasyPrint Alternative (recommended for complex layouts)

For PDFs with >3 layout elements (cards, grids, images, colored sections), use HTML+CSS → WeasyPrint instead of reportlab. Full recipe in `references/html-weasyprint-catalog.md`. Stack:

```
Data (dict) → Jinja2 (optional) → HTML+CSS → WeasyPrint → PDF
```

**Best HTML starting point:** `sparksuite/simple-html-invoice-template` (⭐1718) — adapt for CP use. See `references/github-templates-research.md` for full list of templates and Python PDF libraries.

### Logo preparation for PDF

When the user provides a logo image, remove white background before embedding:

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

Embed with `c.drawImage('logo.png', x, y, w, h, mask='auto')`.

### Wood/product photos

For real wood texture photos, use Wikimedia Commons (free, high-res). URLs for all five major species (pine, larch, beech, ash, oak) are in `references/wood-photo-sources.md`. Wikimedia rate-limits — download one image per 5-10s with `sleep` between curl calls.

As fallback, Pollinations.ai can generate wood-like textures at 512×512 (see pitfall below).

## Pitfalls

- **python-docx uses Cm() for column widths** — set on each row's cells after creating the table: `row.cells[0].width = Cm(1.5)`

[... rest of existing pitfalls kept ...]
- **M.P. (Место Печати)** — add a centered paragraph at the end for documents that need a stamp area: only in installation act typically, not in payment appendix.

### PDF Design Pitfalls (from podokonniki CP project, June 2026)

For commercial proposals matching LOFT BRO style, load `references/loftbro-cp-design-system.md` for the full beige-palette design system, pricing rules (rubles only, no percentages), and anti-patterns.

- **"Добавь границы таблицы" = полные границы всех ячеек.** Когда пользователь после минималистичного дизайна (только горизонтальные линии) говорит «добавь границы» или «обведи таблицу» — он хочет ВИДИМЫЕ рамки у каждой ячейки: border: 1px solid #D5D5D5 на table + thead th + tbody td. Не 0.5px (слишком тонко), не только горизонтальные. Проверять browser_vision что границы реально видны.
- **"Дырка в середине" = убрать page-break и сжать в 1 лист.** Если PDF на 2 страницах и в середине пустота — удалить page-break-before, сжать все отступы (section-title, table-wrap, header, footer), уменьшить шрифты на 0.5-1px, убрать декоративные блоки (features). Проверить через weasyprint что стало 1 pages.
- **fpdf2 + DejaVu = broken multi_cell on long Cyrillic text.** `FPDFException: Not enough horizontal space` across fpdf2 versions 2.7.9–2.8.1. Do not use fpdf2 for Cyrillic PDFs with multi-line text — use reportlab or HTML→weasyprint instead.5 на table + thead th + tbody td. Не 0.5px (слишком тонко), не только горизонтальные. Проверять browser_vision что границы реально видны.
- **"Дырка в середине" = убрать page-break и сжать в 1 лист.** Если PDF на 2 страницах и в середине пустота — удалить page-break-before, сжать все отступы (section-title, table-wrap, header, footer), уменьшить шрифты на 0.5-1px, убрать декоративные блоки (features). Проверить через weasyprint что стало 1 pages.
- **fpdf2 + DejaVu = broken multi_cell on long Cyrillic text.** `FPDFException: Not enough horizontal space` across fpdf2 versions 2.7.9–2.8.1. Do not use fpdf2 for Cyrillic PDFs with multi-line text — use reportlab or HTML→weasyprint instead.
- **reportlab text overlap** — `drawString` with manual y-tracking can cause text rows to collide if spacing is miscalculated. Prefer weasyprint (HTML→PDF) for any layout more complex than a single table.
- **weasyprint is the reliable path** for Cyrillic PDFs with images, tables, and multi-column layouts. Write clean HTML with @page { size: A4; margin: 0 }, use DejaVu Sans, convert with `HTML('file.html').write_pdf('out.pdf')`.
- **Pollinations.ai wood texture images** — usable for product catalogs. Generate at 512×512, sequential curl calls (30s gap). Five species: pine/larch/beech/ash/oak with specific prompts for each grain pattern.
- **User rejects percentage-based pricing** in commercial proposals. Always show absolute ruble amounts — clients must be able to multiply values themselves. "Цены ТОЛЬКО в рублях, не %."
- **User rejects dense tables** — one page with airy layout beats three pages of detailed line items. "Перегруженные таблицы — отказ."
- **Design quality bar is high** — reference is the user's existing LOFT BRO staircase CP (beige #F8F4EE, dark brown #3D2B1F text, round photos, icon features, clean grid). "Троечка — плохо." If the user has shown a reference document, match its design language exactly.
- **reportlab has no multi_cell** — wrap text manually using `stringWidth()` to measure, split by words into lines, draw with `drawString()`. See `references/pdf-reportlab-cyrillic.md`.
- **reportlab manual layout breaks under iterative edits** — `draw_flow_text()` functions that do manual word-wrapping easily corrupt during editing (missing `text` argument on `drawString()`, broken line-drawing loops). For PDFs with >3 layout elements (cards, grids, images, colored sections), switch to **HTML+weasyprint** instead of continuing to patch reportlab. See `references/html-weasyprint-catalog.md`.
- **client-facing visual documents need reference study FIRST** — before building any catalog, price list, or design-forward CP, study 3-7 real references (Behance: furniture catalog, competitor sites). User rejects untested-first-drafts. See `references/html-weasyprint-catalog.md` for reference sources and workflow. **Upgraded June 2026:** use Scout agent to research 5-7 real premium brands (Poliform, Minotti, B&B Italia, Great Dane Furniture, Dribbble/Behance top catalogs), produce a structured report with hex codes and typography, then Designer applies findings. Without this, result rated "твёрдая четвёрочка" — see `references/loftbro-cp-design-system.md` v2.0.
- **Features section with cryptic abbreviations (Ц,Р,К,М,Л) → rejected June 2026.** User found single-letter abbreviations in circles illogical for a woodworking catalog. Replace with text labels + accent dots, or remove entirely for minimalist designs.
- **Full table borders (grid, vertical lines, outer frame) → rejected for premium price lists.** User perceives "Excel look." Top furniture brands use only thin horizontal lines (0.5px #E8E8E8), no verticals, no outer frame. See `references/loftbro-cp-design-system.md` v2.0.
- **Bold/accent-colored prices → rejected for premium catalogs.** Luxury furniture brands treat prices as "part of the design" — regular weight, body text color, right-aligned. Prices inform, don't scream.
- **Single design pass is rarely enough for CP/pricelists.** Expect 2-3 rounds: (1) structural draft, (2) designer polish, (3) Scout-informed full rewrite based on real premium-brand references.
- **Two-page document with "дырка в середине" → compress to one page.** User rejects mid-page empty space and page breaks in price lists. Recipe: (a) remove page-break CSS and HTML div, (b) reduce section-title padding 18→10px, (c) reduce table-wrap padding-bottom 12→6px, (d) shrink body font-size 9→8.5px, (e) tighten cell padding 4→3px, (f) compress service cards 10→8px, (g) remove decorative features section, (h) shrink footer 14→10px. Verify with `fitz.open()` page count after each weasyprint conversion.
- **Premium price list design system v2.0 (June 2026).** Scout research of Poliform, Minotti, B&B Italia, Great Dane Furniture, and top Dribbble/Behance catalogs established: тёплый кремовый фон #F5F2ED (not #F8F4EE), только горизонтальные линии 0.5px #E8E8E8 в таблицах, цены 8.5px regular-weight right-aligned, Serif-логотип + Sans-Serif-данные, тёмный футер #1A1A1A, широкая разрядка заголовков категорий (letter-spacing: 4px, font-weight: 300). See `references/premium-brand-price-list-research.md` for the full 7-brand analysis.
- **python-docx uses Cm() for column widths** — set on each row's cells after creating the table: `row.cells[0].width = Cm(1.5)`
- **Logo image index** — `page.get_images()` returns images in bottom-to-top Z-order. The logo is usually the LAST image, not the first. Verify with `vision_analyze`.
- **Thousand separators** — Russian formatting uses space: `122 400` or comma: `38,400`. Match the template's convention (use non-breaking thin space or regular space).
- **Table borders** — `table.style = 'Table Grid'` gives full borders. For header-only rows, use a different approach.
- **Line items with NO price** — if an item is free ("в подарок"), write it as `0` or `"—"`.
- **Discount logic in additional agreements** — show subtotal → discount percentage → total after discount. Format: `Скидка 10% (13,244₽)`, `Итого с учётом скидки: 119,000₽`.
- **Accumulated phone + Σ discount** — when building payment appendices, show each line separately with its price, then sum to total. The total goes in the last row as "ИТОГО к оплате".
- **Date format** — use Russian format: `14.04.2025 г.` (with period separators and the г. suffix).
- **Today's date** for current documents: `date.today().strftime("%d.%m.%Y")`
- **Multiple documents per project** — name consistently: `1_Prilozhenie_na_oplatu.docx`, `2_Akt_dostavki.docx`, `3_Akt_montazhnykh_rabot.docx`
- **Empty address fields** — leave as `_____________` if the user hasn't provided the address, let them fill it in.
- **Blank client fields in допсоглашения** — user preference: ALL client fields should be blanks (`_____________`) by default. Only fill in if the user explicitly provides the data. The generator's default DATA reflects this.
- **No intermediary's personal data** — do NOT add Андрей's phone, bank details, or personal info to допсоглашения unless the user explicitly includes them in the source document/PDF they share. The document is between Исполнитель and Заказчик, not Андрей.
- **Text replacement across runs** — when replacing words docx-wide, iterate ALL runs in ALL paragraphs AND ALL table cells. python-docx splits text into runs arbitrarily; `old_word` may span multiple runs.
- **Data persistence for допсоглашения** — ALWAYS save the data JSON alongside the generated .docx (e.g., `Dopsogl_obshiy.json` next to `Dopsogl_obshiy.docx`). The generator overwrites the docx but the JSON preserves the original data. Without it, future modifications require fragile extraction from the .docx. When modifying an existing document, prefer: load the saved JSON → edit → re-run generator. Fallback if JSON is lost: extract data from .docx with python-docx (see `references/dopsogl-modify-regenerate.md`).
- **Payment status annotations** — append `— ОПЛАЧЕНО` (or `— ЧАСТИЧНО ОПЛАЧЕНО`, `— НЕ ОПЛАЧЕНО`) to the `amount_text` field of individual payment stages. The generator writes it inline: `1-й этап: 15 000 руб. (пятнадцать тысяч рублей 00 коп — ОПЛАЧЕНО)`.
- **No HTML in .docx** — `python-docx` is NOT HTML-to-docx. Build paragraphs and runs programmatically.
- **`M.P.` (Место Печати)** — add a centered paragraph at the end for documents that need a stamp area: only in installation act typically, not in payment appendix.
- **Page-break creating "holes" in single-page PDFs** — when user says "дырка", "пустое место", "всё на один лист", remove ALL `page-break-before` divs and page2-header blocks. Compress padding, reduce fonts, remove decorative sections. Full recipe in `references/loftbro-pricelist-recipe.md`.
- **0.5px #E8E8E8 borders invisible in PDF** — bump to 1px minimum, use `#D5D5D5` or darker. Apply `border` (not `border-bottom` only) to th, td, and the table element. User requires VISIBLE grid lines.
- **Single-letter abbreviations in circles (Ц,Р,К,М,Л) rejected** — users find them meaningless. Replace with full-word labels or remove section entirely.

## File Structure Convention

```
/opt/data/<project>/docs/
├── generate_docs.py    ← script that runs all generation
├── 1_Prilozhenie_na_oplatu.docx
├── 2_Akt_dostavki.docx
└── 3_Akt_montazhnykh_rabot.docx
```

Deliver via `MEDIA:/path/to/file` in Telegram — files under 50MB send natively.

---

## Commercial Proposals (КП) — Staircase Business (Андрей)

### When to Use

Generate a commercial proposal (коммерческое предложение) for metal staircases. This is a **one A4 page** document with photos, styled tables, and contact info — NO legal details (ИНН, ОГРНИП), NO logo (for КП — they go in contracts/acts only).

### User Preferences (Андрей — stair builder)

These are hard-won corrections. Follow for EVERY КП document:

**Content rules:**
- **NO logo/brand** — only raw data from the user's screen
- **NO signature, stamp, or ИП реквизиты** (ИНН, ОГРНИП, банк)
- **Only contact info**: name + phone number (typically `8 921 408-99-90`), no legal entity details
- **Phone format**: `8 XXX XXX-XX-XX` in large orange/amber text (14pt+), with a small grey label like `консультации и замер`
- **Remove zero-cost items** — lines with `— ₽` / 0 value should be omitted entirely

**Layout rules:**
- **One A4 page** — compact layout: tight margins (1-1.5cm), 8-9pt table fonts, photos scaled to fit
- **FLAT layout, NO wrapper tables** — content goes directly into `doc` (flat paragraphs + tables). Do NOT place content inside a wrapper table cell.
- **Photo sizes**: keep small enough to leave room for tables on same page. 2-photo strip: ~6.8-7.5cm each. Main photo: ~6.8-7.5cm.
- **Color palette**: dark slate `#2C3E50` (headers, bars), amber `#E67E22` (headings, phone), white `#FFFFFF` (text on dark)
- **Variants**: use gold badge (single-cell table with `#B8860B` shading) for `Вариант №1 — Металл`
- **Grand total**: dark navy `#1A1A3A` background with gold `#FFC832` text, 13-14pt
- **Bottom contact bar**: single-cell borderless table with `#2C3E50` shading, light grey `#C8C8C8` text

### КП Document Structure (top-to-bottom)

```
1. Title: "КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ" — 20-22pt bold, centered
2. Subtitle: 10pt grey italic, "Металлокаркас лестницы по индивидуальному проекту"
3. ID: 8pt grey, "ID комплектации: 137.32.20"
4. Client + Photo row (2-col table):
   - Left: client info block + contact (name 11pt bold, phone 14pt amber E67E22)
   - Right: main photo ~6.8-7.5cm
5. Photo strip (2-col table): two more photos ~6.8cm each
6. Section label: "Вариант №1 — Металл" — 11pt amber bold
7. Items table (3-col: № / Наименование / Сумма):
   - Header: dark slate bg, white text
   - Data rows: zebra striping, amber-tinted price column
   - Remove zero-cost items
8. Subtotal + Additional rows
9. Discounts section: separate table with green-tinted price column
10. Grand total: dark navy bg, gold text
11. Footer: dark slate bg, light grey contact text
```

### КП Helper Functions

```python
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import nsdecls as nd
from docx.oxml import parse_xml

def shade(cell, color_hex):
    cell._tc.get_or_add_tcPr().append(
        parse_xml(f'<w:shd {nd("w")} w:fill="{color_hex}"/>'))

def noborder(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    b = parse_xml(f'<w:tcBorders {nd("w")}></w:tcBorders>')
    for e in ['top', 'left', 'bottom', 'right']:
        b.append(parse_xml(f'<w:{e} {nd("w")} w:val="nil"/>'))
    tcPr.append(b)

def txt(cell, text, size=10, bold=False, color=None, align=None):
    p = cell.paragraphs[0] if cell.paragraphs[0].text == '' else cell.add_paragraph()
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

### КП Photo Paths (stairs project)

- Main photo (construction site): `/opt/data/stairs-miniapp/docs/photo_3.jpg`
- Close-up stringer: `/opt/data/stairs-miniapp/docs/photo_2.jpg`
- 3D/frame section: `/opt/data/stairs-miniapp/docs/photo_1.jpg`
- Phone contact: `8 921 408-99-90` (store in Vault as `andrey_phone`)

### КП Iteration Pattern

КП typically needs 3-5 correction rounds. Save generation scripts as `make_kpN.py` in the project docs folder:
```python
# Save script, patch + rerun (not rewrite from scratch)
uv run python3 /opt/data/stairs-miniapp/docs/make_kp4.py
```

### Editing Existing DOCX Documents

When the user sends an existing DOCX and asks to change values:

**Step 1: Read the document first:**
```python
from docx import Document
doc = Document('path/to/file.docx')
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f'{i}|{p.text}')
for ti, table in enumerate(doc.tables):
    print(f'Table {ti}:')
    for ri, row in enumerate(table.rows):
        cells = [cell.text for cell in row.cells]
        print(f'  Row {ri}: {cells}')
```

**Step 2: Modify table cell values:**
```python
cell = doc.tables[table_idx].rows[row_idx].cells[col_idx]
p = cell.paragraphs[0]
p.clear()
run = p.add_run('23 000')
run.font.size = Pt(11)
```

**Step 3: ALWAYS recalculate totals:**
After changing any numeric value:
1. Sum all affected rows manually in Python
2. Update the ИТОГО/Total cell with the new sum
3. Both changes required — user expects both

**Paragraph index trap:** When reading a DOCX, paragraph indices may be surprising (empty paragraphs between content). Match by content, not position:
```python
for i, p in enumerate(doc.paragraphs):
    if p.text.strip() == '10.06.2026 г.':
        p.runs[0].text = '12.06.2026 г.'
        break
```

### КП Pitfalls (in addition to main pitfalls list)

- **`nsdecls("w")` NameError** — if you import nsdecls, alias it to `nd` to avoid name collision in f-strings.
- **Cell first paragraph reuse** — newly created table cells already have one empty paragraph. Check for it and reuse instead of calling `add_paragraph`.
- **Image too large** — photos > 16cm break within A4 margins. Scale to `Cm(16)` max.
- **Gradient/shading on paragraphs** — use single-cell table with `shade()` as workaround.
- **ModuleNotFoundError: No module named 'docx'** — system python3 doesn't have it. Always use `uv run python3`.
- **Multiple iteration rounds expected** — КП typically needs 3-5 correction rounds. Save script as .py file for reusable patching.
