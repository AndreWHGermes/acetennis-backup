# GitHub Templates for Commercial Proposals & Price Lists

Research conducted June 2026. Best open-source templates and generators for professional document creation.

## Best HTML Invoice/CP Template

**sparksuite/simple-html-invoice-template** (⭐1718)
- https://github.com/sparksuite/simple-html-invoice-template
- Clean, responsive, table-based layout
- Single `invoice.html` file — easy to adapt
- Pattern: logo + company info + client info + items table + total
- Adapt for CP: replace invoice fields with product catalog, add material swatches

## Other Notable Templates

| Project | Stars | Notes |
|---------|-------|-------|
| anvilco/html-pdf-invoice-template | ⭐96 | React + Node, browser-to-PDF |
| Invoicebus/html-invoice-generator | ⭐173 | JS editor for HTML templates |
| Inambe/html-invoice-template | ⭐21 | Simple printable layout |
| barbosa89/invoice-template | ⭐24 | Bootstrap 3/4 support |

## Python PDF Stack (recommended)

```
Data (dict/JSON) → Jinja2 template (HTML+CSS) → WeasyPrint → PDF
```

**Why this stack:**
- Full CSS3 support (flexbox, grid, @page, headers/footers)
- No browser/WebKit dependency (unlike pdfkit/wkhtmltopdf)
- Cyrillic works out of the box with DejaVu fonts
- Jinja2 allows template inheritance and variable injection
- WeasyPrint v69+ actively maintained (Kozea, ⭐9295)

## Python PDF Libraries (ranked)

1. **WeasyPrint** (⭐9295) — HTML+CSS→PDF, best for designed documents
2. **borb** (⭐3566) — Programmatic PDF, good for data-driven layouts
3. **xhtml2pdf** (⭐2388) — HTML→PDF via ReportLab, weaker CSS
4. **fpdf2** (⭐1524) — Simple, fast, but ⚠️ Cyrillic bug on multi_cell >200 chars
5. **ReportLab** — Industrial standard, complex API, no HTML rendering

## Typst Alternative

**typst/typst** (⭐54411) — Modern markup language, faster than LaTeX. Key templates:
- `ad-si/invoice-maker` (⭐170) — CLI generator from Typst/YAML
- `leonieziechmann/invoice-pro` (⭐32) — DIN 5008 standard, QR codes

Typst gives typographic quality without CSS wrangling. Worth exploring for future projects.

## React/TypeScript Options

- `pdfme/pdfme` (⭐4417) — WYSIWYG PDF template designer
- `OnedocLabs/react-print-pdf` (⭐2549) — React components for PDF
- `htmldocs-js/htmldocs` (⭐735) — React+JSX+Tailwind→PDF

## Self-Hosted Billing Platforms (for later)

- InvoiceNinja (⭐9832) — Laravel + React, full invoicing
- Akaunting (⭐9897) — Laravel, online accounting
- Crater (⭐8302) — Laravel + Vue, self-hosted invoicing

## Key Design Patterns (from all templates)

1. **Clean table-based layout** — works across all renderers
2. **Firm colors (1-2 accents + neutrals)** — not rainbow
3. **Typographic hierarchy** — size + weight, not color
4. **White space** — air between sections > cramming
5. **@page { size: A4; margin: 12mm }** — standard for PDF output
6. **DejaVu Sans** — most reliable Cyrillic font across tools
