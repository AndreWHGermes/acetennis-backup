# LOFT BRO Commercial Proposal Design System

Visual identity rules for LOFT BRO commercial proposals and product catalogs. Derived from the existing staircase CP and refined through the podokonniki project (June 2026).

## Color Palette

| Role | Hex | Usage |
|------|-----|-------|
| Background | `#F8F4EE` | Main page background (warm beige) |
| White card | `#FFFFFF` | Card backgrounds, table rows |
| Dark text | `#3D2B1F` | Headings, company name, table headers |
| Body text | `#6B6052` / `#777777` | Paragraphs, descriptions |
| Accent | `#C4956A` | Prices, dividers, phone number, total rows |
| Muted | `#B8A898` | Taglines, secondary text, labels |
| Light border | `#EDE5DA` | Table borders, horizontal rules |
| Section bg | `#F0EBE2` | Table section headers |
| Dark bar | `#3D2B1F` | Header backgrounds, dark sections |

## Typography

- **Font:** DejaVu Sans (supports Cyrillic, available on all Linux systems)
- **Headings:** 18-24px, weight 800, color `#3D2B1F`
- **Body:** 7-9px, color `#6B6052` or `#777`
- **Prices:** 10-14px, weight 800, color `#C4956A`
- **Small labels:** 5-7px, color `#B8A898`

## Header Pattern

```
Left:                            Right:
АРТ-СТУДИЯ ЛЕСТНИЦ               КОММЕРЧЕСКОЕ
LOFT BRO                         ПРЕДЛОЖЕНИЕ
деревянные подоконники из массива (subtitle in small)
```

- Top border: 2px `#C4956A` or `#DDD4C5`
- Company name: 22px, weight 800, `#3D2B1F`
- CP title: 22-24px, weight 800, `#3D2B1F`

## Layout Elements

### Round Photo
- 85-115px diameter, `border-radius: 50%`
- Wood texture or product photo
- Positioned left of about text block

### Wood Swatch Cards
- Square cards in a horizontal row (5 across)
- Each: photo + name + price
- Background: `#FFFFFF`, border-radius 6-8px

### Price Tables
- Header: `#3D2B1F` background, white text
- Alternating rows: white / `#FAF7F3`
- Section headers: `#F0EBE2` background, bold
- Total row: `#FFF8ED` background, 2px `#C4956A` border top+bottom
- Color dot before material name (8px square, rounded 2px)

### Feature Icons
- Row of 4-6 circular icons
- Icons: emoji or simple SVG
- Labels: 5-7px, centered below icon

### CTA Footer
- Separated by `#EDE5DA` border
- Phone: 14px, weight 800, `#C4956A`
- Address and timeline in small muted text

## Anti-Patterns (user-rejected)

❌ **Dense multi-page tables** — user: \"это очень плохой результат\"
❌ **Percentage-based pricing** — always absolute rubles per unit
❌ **AI-generated photos of real objects** — user notices immediately
❌ **Dark/monochrome themes** — always light, warm, natural
❌ **Overloaded pages** — one page with air > three crammed pages
❌ **Text overlap** — weasyprint HTML > reportlab manual layout
❌ **Personal phone on partner-facing CP** — do NOT embed 8 921 408-99-90 or any personal contact unless user explicitly instructs. Product catalogs meant for partners to share with THEIR clients must not carry the owner's personal number. Use generic text like \"звоните или пишите\" or leave contact blank until the user says otherwise.
❌ **\"15 лет\", \"сушильная камера\"** — user explicitly rejects these phrases. Keep about section factual but brief: \"Столярное производство полного цикла\", \"Собственный покрасочный цех\", \"Работаем без посредников\".
❌ **\"Бесплатный выезд инженера\"** — user corrected to PAID: \"Выезд инженера-замерщика — 2 000–2 500 ₽ (в зависимости от удалённости)\". Never claim free services unless user confirms.
❌ **Typst for mixed layouts** — Typst (⭐54k) is great for pure-text documents but fails on complex tables with images and mixed formatting (text overflow, layout collapse). For CP/pricelists with tables + images + multi-column blocks, always use HTML+weasyprint.

## Page Structure (product catalog)

```
1. Header (brand + title)
2. About block (round photo + text)
3. Material cards or table
4. Finish/paint options
5. Additional elements (optional)
6. Example calculation
7. Feature icons
8. CTA footer (phone + address + timeline)
```

## Reliable Tools for CP/Pricelist PDF (ordered by reliability)

| Tool | Reliability | Best For |
|------|-------------|----------|
| **HTML + WeasyPrint** | ✅✅✅ Always works | Mixed layouts: tables + images + multi-column. Default choice. |
| **Typst** | 🟡 Limited | Pure-text documents. BUG: fails on tables with mixed formatting (text overflow, layout collapse). Tested June 2026. |
| **reportlab** | 🟡 Manual | Single-type layouts. Fragile — manual word-wrapping breaks under edits. |
| **fpdf2** | ❌ Broken | Do NOT use. `multi_cell` crashes on Cyrillic >200 chars across all versions. |

**Conversion command:** `uv run --with weasyprint python3 -c "from weasyprint import HTML; HTML('catalog.html').write_pdf('output.pdf')"`

## File Conventions

- HTML template: `catalog.html`
- Output PDF: `podokonniki_prais.pdf` (or relevant product name)
- Textures: `textures/<species>.jpg`
- Logo: `loftbro_logo.png` (transparent background)
- Conversion: `uv run --with weasyprint python3 -c "from weasyprint import HTML; HTML('catalog.html').write_pdf('output.pdf')"`
