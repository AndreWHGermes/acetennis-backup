# LOFT BRO Pricelist Recipe (HTML+WeasyPrint → 1-page A4 PDF)

Complete recipe for a compact, professional price list validated through 3 design iterations and 2 designer-agent reviews (June 2026). Final result: **5/5 from user**.

## Stack

```
Data (prices) → HTML+CSS → WeasyPrint → 1-page A4 PDF
```

Convert: `uv run --with weasyprint python3 -c "from weasyprint import HTML; HTML('catalog.html').write_pdf('output.pdf')"`

## Design System (Final — Minimalist Luxury)

```css
--bg: #F5F2ED;        /* warm cream, not pure white */
--white: #FFFFFF;
--dark: #1A1A1A;       /* not pure black */
--body: #6B6B6B;
--accent: #8B6914;     /* gold-brown */
--border: #D5D5D5;     /* visible but subtle, 1px */
--row-alt: #FAFAFA;    /* minimal zebra contrast */
```

### Typography
- **Logo:** DejaVu Serif, 20px, weight 700
- **Section titles:** DejaVu Sans Light, 7.5px, uppercase, letter-spacing 3.5px
- **Table headers:** 6px, uppercase, muted color
- **Body:** 8.5px, DejaVu Sans
- **Prices:** 8.5px, regular weight (NOT bold), right-aligned, `#1A1A1A`

### Tables
- **Borders:** 1px solid `#D5D5D5` on ALL cells (table + th + td). Use `border-collapse: collapse`.
- **No full-grid backgrounds** — zebra rows only on even rows, minimal contrast
- **Section dividers:** accent-colored dot + uppercase label row
- **Column widths:** name auto, description auto, prices fixed with `white-space: nowrap`

## Single-Page Compression (CRITICAL)

When user says "дырка", "пустое место", "на один лист":

1. **Remove page-break divs** — they force a break and create a half-empty second page
2. **Remove page2-header blocks** — no need for repeated headers on single page
3. **Compress all vertical spacing:**
   - `section-title padding`: 18px→10px top
   - `table-wrap padding-bottom`: 12px→6px
   - `cell padding`: 4px→3px (header), 4px→3px (body)
   - `service-card padding`: 10px→8px
   - `example padding`: 10px→8px
   - `footer padding`: 14px→10px
4. **Remove decorative sections** — features/promo strips that don't carry price data
5. **Reduce body font-size**: 9px→8.5px
6. **Reduce gap between service cards**: 10px→8px
7. **Verify with fitz**: `fitz.open('output.pdf').page_count` must be 1

## Borders Visibility

User REQUIRES visible grid lines on all table cells. If using 0.5px `#E8E8E8`, lines are invisible in PDF. Fix:
- Bump to **1px** minimum
- Use `#D5D5D5` or darker for border color
- Apply `border` (not `border-bottom` only) to `th`, `td`, AND the `<table>` element itself

## Anti-Patterns (User-Rejected)

❌ Phone number in price list (personal contact — remove)
❌ "15 лет", "сушильная камера" — rejected phrases
❌ "Бесплатный выезд инженера" — use real price: 2 000–2 500 ₽
❌ Bold/accent-colored prices — keep regular weight, neutral color
❌ Percentages in main price tables — only rubles
❌ Dark theme — always light/warm
❌ Glassmorphism, rainbow gradients
❌ AI-generated images of real objects
❌ Single-letter abbreviations in circles (Ц,Р,К,М,Л) — meaningless to users
❌ Page-break creating half-empty pages — single page is preferred

## File Structure

```
/opt/data/stairs-miniapp/docs/
├── podokonniki_catalog.html   ← source (edit this)
└── podokonniki_prais.pdf      ← output (regenerate)
```

## Research Phase (Before Design)

1. Scout studies 5-7 top brands (Behance, Dribbble, Awwwards, real sites)
2. Designer applies findings to HTML
3. User reviews → iterate until 5/5
