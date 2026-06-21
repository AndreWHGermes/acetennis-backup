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

---

## Version 2.0 — Premium Minimalist (2026 top-tier, Scout-researched)

**When to use:** Client-facing commercial proposals and price lists that must compete with top furniture brands. This system emerged from research of 7 luxury furniture brands (Poliform, Minotti, B&B Italia, Great Dane Furniture, Dribbble/Behance top catalogs) and replaces the v1 warm-beige system for price lists.

### Color Palette v2

| Role | Hex | Usage |
|------|-----|-------|
| Page background | `#F5F2ED` | Warm cream (like uncoated paper) — key luxury signal |
| Table/card background | `#FFFFFF` | White cards on cream page |
| Primary text | `#1A1A1A` | Near-black, not pure black — softer |
| Secondary text | `#6B6B6B` | Muted grey for descriptions |
| Accent | `#8B6914` | Gold-brown, used sparingly (section dots only) |
| Table lines | `#D5D5D5` | 1px full grid (when user requests borders; default: 0.5px horizontal-only `#E8E8E8`) |
| Zebra stripe | `#FAFAFA` | Minimal contrast, every other row |
| Footer | `#1A1A1A` | Dark footer block (Poliform/Minotti signature) |

### Typography v2

| Element | Font | Size | Weight | Notes |
|---------|------|------|--------|-------|
| Logo | DejaVu Serif | 20-24px | 400 | Serif = tradition + quality |
| Section headers | DejaVu Sans | 8px | 300 Light | `letter-spacing: 4px`, uppercase |
| Table headers | DejaVu Sans | 7-8px | 300 Light | Uppercase, wide spacing |
| Product names | DejaVu Sans | 8-9px | 500 Medium | |
| Descriptions | DejaVu Sans | 8px | 400 | `color: #6B6B6B` |
| Prices | DejaVu Sans | 8-9px | 400 Regular | NOT bold, NOT accent-colored — "price as part of design" |
| Category rows | DejaVu Sans | 7-8px | 300 Light | Uppercase, dot indicator |

### Table Rules v2.1 — FINAL (user-approved, June 2026)

**⚠️ Border rule is now USER-DRIVEN, not absolute.** Start with horizontal-only (luxury minimalism). If user asks for full grid lines, switch to 1px #D5D5D5 on every cell. Do NOT debate — the user will say \"добавь разметки линии\" and expect it done.

```css
/* DEFAULT: horizontal-only 0.5px (luxury catalog style) */
/* SWITCH: when user says \"добавь линии / обведи границы\" → 1px full grid */
.price-table {
  border-collapse: collapse;
  border: 1px solid #D5D5D5;   /* full outer frame */
}
.price-table th,
.price-table td {
  border: 1px solid #D5D5D5;   /* every cell bordered */
  padding: 3px 8px;
}
.price-table th {
  font-size: 6px;
  font-weight: 600;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 1px;
}
/* Zebra — minimal contrast */
.price-table tr:nth-child(even) td {
  background: #FAFAFA;
}
/* Category rows */
.price-table .section-row td {
  font-weight: 600;
  font-size: 7px;
  color: #8B6914;
  text-transform: uppercase;
  letter-spacing: 2px;
  padding: 5px 8px;
}
/* Prices — regular weight, right-aligned, body color */
.price-table td.col-price {
  text-align: right;
  font-weight: 400;
  color: #1A1A1A;
  white-space: nowrap;
}
```

### Anti-Patterns v2.1 (user-validated, June 2026)

❌ **Cryptic letter abbreviations** (Ц, Р, К, М, Л in circles) — user: "нелогичные". Remove features section entirely, or use text labels with accent dots.
❌ **Bold/accent-colored prices** — "цена как часть дизайна". Regular weight 400, body color #1A1A1A, 8-9px.
❌ **Skipping brand research** — Scout must research 5-7 real premium brands before final design. 10min research prevents full redesign cycles.
❌ **Multi-page without user request** — user: "размести на один лист чтобы не было пустого места". Default to ONE compact A4 page. Remove decorative sections to fit.
❌ **Page-break creating mid-content holes** — user: "в середине дырка". Remove page-break, compress everything into single continuous scroll.
❌ **Empty space between sections** — every pixel must earn its place. Remove features/about sections, compress paddings (18→10px section titles, 12→6px table wraps), reduce fonts (body 8.5px) before converting.

### Scout + Designer Collaboration Pattern

For any client-facing visual document where "good enough" is not acceptable:

1. **Scout** researches 5-7 real premium brands in the niche (Behance, Dribbble, Awwwards, competitor sites)
2. **Scout** produces a structured report: color palettes, typography, table patterns, specific hex codes
3. **Designer** applies findings to create a completely new design (not patch — rewrite)
4. **User** evaluates against the research references, not against the previous iteration

This pattern produced the v2 system. Skipping it results in "твёрдая четвёрочка" at best.

### Page Structure v2.1 (compact single-page, user-preferred)

```
1. Header: Serif logo left, small-caps label right, thin line below
2. Intro: one-line description (no about block, no photo — removed for compactness)
3. Price tables (3): подоконники → откосы → наличники — continuous, no page-break
4. Services: 2-column grid
5. Example calculation: subtle card with total highlight
6. Footer: dark #1A1A1A, 3 columns
```

**Compression checklist for single-page fit:**
- Remove features section entirely (saves ~30px)
- Body font: 8.5px, table text: 8px, header padding: 14px (was 20px)
- Section title padding: 10px top (was 18px), table-wrap: 6px bottom (was 12px)
- Cell padding: 3px 8px (was 4-6px 10px)
- Service cards: 8px padding (was 14px), 8px gap (was 10px)
- Page-break: REMOVE entirely
- Convert with weasyprint, verify 1 page with `fitz`

### Quick Conversion

```bash
uv run --with weasyprint python3 -c "from weasyprint import HTML; HTML('catalog.html').write_pdf('output.pdf')"
```

---

## File Conventions

- HTML template: `catalog.html`
- Output PDF: `podokonniki_prais.pdf` (or relevant product name)
- Textures: `textures/<species>.jpg`
- Logo: `loftbro_logo.png` (transparent background)
- Conversion: `uv run --with weasyprint python3 -c "from weasyprint import HTML; HTML('catalog.html').write_pdf('output.pdf')"`
