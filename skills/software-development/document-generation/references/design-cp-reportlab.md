# Design-Forward Commercial Proposal — Reportlab Pattern

Full recipe for building visually-rich, client-facing commercial proposals with reportlab. Built and battle-tested on the wooden windowsills project (LOFT BRO, June 2026).

## When to use

- Multi-page commercial proposals that need to IMPRESS, not just inform
- Products with visual variety (materials, colors, finishes) — wood species, paint types, fabric swatches
- Client needs to understand options at a glance, then get a rough price
- CTA is "schedule an engineer visit for precise measurement" — not "buy now"

## Structure (4 pages, A4)

```
Page 1: COVER
  - Dark band with logo (transparent PNG, ~55×31mm)
  - Title + subtitle
  - Company descriptor ("межэтажные лестницы... а ещё подоконники")
  - Color swatch strip (5 wood species as colored squares)
  - Date + "Коммерческое предложение"

Page 2: ABOUT + MATERIALS
  - "Кто мы" — 2 paragraphs, no fluff
  - Divider line (amber)
  - "Материалы" — 5 wood cards with:
    * Color swatch (16mm tall, wood-like hex color)
    * Name on swatch (white text)
    * Starting price on swatch
    * 2-line description below
  - Layout: 3 cards top row, 2 cards bottom row (centered)

Page 3: PAINT TYPES + PRICES
  - "Типы покраски" — 4 cards (2×2 grid)
    * Title + surcharge badge + 2-line description
  - Divider
  - "Размеры и цены" — brief sizing info + simple price table
  - Color dot per wood species in table
  - "Откосы и наличники" — 3 bullet points

Page 4: EXAMPLE + PROCESS + CTA
  - Full worked example (window 2×1.5m, oak)
  - "Как мы работаем" — 4 numbered steps
    * Step 2 is "Выезд инженера" — this IS the CTA
  - CTA box with logo, phone, address
```

## Logo preparation

Remove white background from user-supplied logo:

```python
from PIL import Image
img = Image.open('logo.jpg').convert('RGBA')
data = img.getdata()
new = []
for r, g, b, a in data:
    if r > 240 and g > 240 and b > 240:
        new.append((r, g, b, 0))  # transparent
    else:
        new.append((r, g, b, a))
img.putdata(new)
img.save('logo.png', 'PNG')
```

Embed in reportlab: `c.drawImage(logo_path, x, y, width, height, mask='auto')`

## Color palette

```python
DARK   = HexColor('#2C3E50')   # headers, dark bands
AMBER  = HexColor('#E67E22')   # accents, phone, CTA border
BG     = HexColor('#F8F9FA')   # alternating row background
LGRAY  = HexColor('#AAAAAA')   # subtle labels
```

Wood swatch colors (realistic hex):
- Pine: `#D4B896`
- Larch: `#C4956A`
- Beech: `#D4B8A0`
- Ash: `#C4B490`
- Oak: `#B8976E`

## Key patterns

### Wood card (swatch + name + price + description)

```python
def wood_card(c, x, y, w, name, desc, wood_color, price):
    swatch_h = 16*mm
    draw_rect(c, x, y-swatch_h, w, swatch_h, wood_color)
    # Subtle grain lines
    c.setStrokeColor(HexColor('#00000015'))
    for i in range(4):
        ly = y - 4*mm - i*3.5*mm
        c.line(x+4*mm, ly, x+w-4*mm, ly + (i-2)*0.5*mm)
    c.setFont('DJVb', 10); c.setFillColor(WHITE)
    c.drawString(x+4*mm, y-6*mm, name)
    c.setFont('DJV', 7)
    c.drawString(x+4*mm, y-11*mm, price)
    y2 = y - swatch_h - 2*mm
    c.setFont('DJV', 7); c.setFillColor(HexColor('#555555'))
    y2 = draw_flow(c, x+1*mm, y2, desc, size=7, width=w-2*mm, lh=3.8)
    return y2
```

### Numbered steps with colored circles

```python
for num, title, desc in steps:
    draw_rect(c, M, y-6*mm, 7*mm, 7*mm, AMBER)
    c.setFont('DJVb', 10); c.setFillColor(WHITE)
    c.drawCentredString(M+3.5*mm, y-1.5*mm, num)
    c.setFont('DJVb', 9); c.setFillColor(DARK)
    c.drawString(M+12*mm, y-1*mm, title)
    c.setFont('DJV', 7); c.setFillColor(HexColor('#777777'))
    draw_flow(c, M+12*mm, y-6*mm, desc, size=7, width=W-2*M-16*mm, lh=3.5)
    y -= 17*mm
```

### CTA box with border + logo

```python
draw_rect(c, M, y-28*mm, W-2*M, 28*mm, HexColor('#FFF8ED'))
c.setStrokeColor(AMBER); c.setLineWidth(0.8)
c.rect(M, y-28*mm, W-2*M, 28*mm, fill=0, stroke=1)
c.drawImage(logo_path, W/2-12*mm, y-24*mm, 24*mm, 14*mm, mask='auto')
c.drawCentredString(W/2, y-23*mm, '8 921 408-99-90')
```

## Text wrapping helper (reportlab has no multi_cell)

```python
def draw_flow(c, x, y, text, font='DJV', size=9, color=None, width=None, lh=5.5):
    if color is None: color = HexColor('#444444')
    c.setFont(font, size); c.setFillColor(color)
    max_w = width or (W - 2*M)
    words = text.split(' '); lines = []; line = ''
    for wrd in words:
        test = line + (' ' if line else '') + wrd
        if c.stringWidth(test, font, size) <= max_w: line = test
        else:
            if line: lines.append(line)
            line = wrd
    if line: lines.append(line)
    y0 = y
    for ln in lines: c.drawString(x, y0, ln); y0 -= lh*mm
    return y0
```

## Design rules (user preferences, learned from Sablino + Podokonniki)

1. **Client-facing = light and airy.** Dark bands for headers, but body is white/light. No dark-mode PDFs.
2. **One idea per section.** Don't cram pricing, materials, and process into one page.
3. **Show, don't tell.** Wood swatches as colored blocks. Paint types as cards. Numbers in tables.
4. **CTA is a person, not a button.** "Выезд инженера" is warmer than "Закажите сейчас".
5. **Logo must be on transparent background.** Remove white bg with PIL before embedding.
6. **Prices are mid-market, not ranges of ranges.** One number or tight range per item.
7. **No legal details.** Commercial proposals ≠ contracts. No INN/OGRNIP/bank unless user asks.
