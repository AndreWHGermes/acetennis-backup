# Business Document Template (python-docx)

This is the annotated generation script used for creating a commercial proposal (КП) for metal staircases. Adapt for any business document.

## Structure

1. **Logo** — borderless single-cell table, top-left
2. **Title** — centered, 22pt bold
3. **Client info** — borderless 3×2 table
4. **Photo section** — 2-column table + full-width image
5. **Items table** — styled with alternating rows, merged subtotals
6. **Discounts table** — green-tinted, merged totals
7. **Grand total** — dark navy row, gold text
8. **Footer** — contractor name, INN, signature + stamp PNG

## Key Transformation Ideas

| Source | Document element |
|--------|------------------|
| Excel table (prices) | Styled table with zebra striping |
| Photos of work | Embedded images (side-by-side or full-width) |
| Client name/address | Borderless info table |
| Discount section | Separate table with green highlight |
| Bottom-line price | Bold accent row (navy + gold) |
| Contractor details | Signature + stamp combined PNG |

## Running

```bash
uv run python3 script.py
# Or with explicit sys.path:
python3 -c "
import sys
sys.path.insert(0, '/opt/hermes/.venv/lib/python3.13/site-packages')
exec(open('script.py').read())
"
```

## Color coding convention

- **Header rows**: `#2B2B2B` with white text
- **Zebra striping**: `#F9F9F9` / `#FFFFFF`
- **Price cells**: `#FFF8E1` (light gold)
- **Badges/labels**: `#B8860B` (gold)
- **Subtotals**: `#1A3A4A` (dark teal)
- **Discount cells**: `#E8F5E9` (light green)
- **Discount totals**: `#2B5A2B` (dark green)
- **Grand total**: `#1A1A4A` bg + `#FFC832` text
