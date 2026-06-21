# Premium Brand Price List Design Research
## Scout Research — June 2026

Condensed findings from 7 premium furniture/interior brands. Sources: Behance, Dribbble, Awwwards, brand websites.

---

## Key Findings (7 Examples)

| # | Brand/Source | Key Takeaway |
|---|-------------|--------------|
| 1 | **Great Dane Furniture** | Warm cream bg #F2F0E6, Serif headlines, lifestyle photos |
| 2 | **Poliform** | Black footer, monochrome scheme, uppercase nav |
| 3 | **Minotti** | 3-column catalog grid, Serif logo + Sans-Serif UI, wide letter-spacing |
| 4 | **C E N T R E Catalog** (Dribbble 55❤️) | Lookbook format, Serif branding, thin dividers |
| 5 | **Luxury Brown Bi-fold** (Dribbble) | Brown palette, photo-left data-right spread layout |
| 6 | **Minimal Catalog** (Dribbble 43k👁️) | Absolute minimalism, 3 hierarchy levels with single font |
| 7 | **B&B Italia** + trends | Terracotta accent #C75B39, warm cream or white bg |

---

## Design System v2.0 (Applied to LOFT BRO)

### Colors
```
Background:     #F5F2ED (warm cream, NOT pure white)
White cards:    #FFFFFF
Dark text:      #1A1A1A (NOT pure black)
Body text:      #6B6B6B
Accent:         #8B6914 (golden-brown)
Borders:        #E8E8E8 (0.5px only)
Row zebra:      #FAFAFA (minimal contrast)
Footer:         #1A1A1A (dark)
```

### Typography
```
Logo:           Serif (DejaVu Serif / Playfair Display)
Category titles: Sans-Serif Light, 7.5px, letter-spacing: 3.5px, uppercase
Table headers:  Sans-Serif, 6px, uppercase, muted color
Wood names:     Sans-Serif, 600 weight
Prices:         Sans-Serif Regular 8.5px, right-aligned, body text color
Descriptions:   Sans-Serif Light 8.5px
```

### Table Rules
- Only horizontal lines, 0.5px #E8E8E8
- NO vertical dividers, NO outer frame
- Zebra: #FAFAFA every even row (minimal contrast)
- Category separators: accent-colored dot + uppercase label
- Prices: regular weight, right-aligned, not bold, not accent-colored

### Anti-Patterns (REJECTED)
❌ Full table borders (vertical + outer) — "Excel look"
❌ Bold/accent-colored prices — "screaming"
❌ Single-letter abbreviations in circles (Ц,Р,К,М,Л) — "illogical"
❌ Empty mid-page space / page breaks in price lists — compress to one page
❌ Decorative features section in compact layouts — remove to save space

### Compression Recipe (2 pages → 1 page)
When user says "дырка в середине" or "всё на один лист":
1. Remove `page-break-before: always` CSS and the page-break `<div>`
2. Reduce section-title padding: 18px → 10px
3. Reduce table-wrap padding-bottom: 12px → 6px
4. Shrink body font-size: 9px → 8.5px
5. Tighten cell padding: 4px → 3px
6. Compress service cards: padding 10px → 8px
7. Remove decorative features section entirely
8. Shrink footer: padding 14px → 10px, font 7px → 6.5px
9. Verify: `fitz.open().page_count` after each weasyprint run

---

## Brand References for Future Research
1. Great Dane Furniture — greatdanefurniture.com
2. Poliform — poliform.it
3. Minotti — minotti.com
4. B&B Italia — bebitalia.com
5. Awwwards Furniture category — awwwards.com/websites/furniture
6. Dribbble: search "furniture catalog", "price list", "premium brochure"
7. Behance: search "furniture catalogue design", "premium brochure furniture"
