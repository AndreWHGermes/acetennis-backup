# PDF Generation with Reportlab (Cyrillic-safe)

Use when fpdf2 fails with "Not enough horizontal space to render a single character" on Russian text with DejaVu fonts.

## Minimal recipe

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

font_dir = '/usr/share/fonts/truetype/dejavu'
pdfmetrics.registerFont(TTFont('DJV', font_dir + '/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DJVb', font_dir + '/DejaVuSans-Bold.ttf'))

W, H = A4
M = 18 * mm
c = canvas.Canvas('output.pdf', pagesize=A4)

# Draw a filled rectangle
c.setFillColor(HexColor('#2C3E50'))
c.rect(M, H - 30*mm, W - 2*M, 10*mm, fill=1, stroke=0)

# Draw text (centered)
c.setFont('DJVb', 16)
c.setFillColor(HexColor('#FFFFFF'))
c.drawCentredString(W/2, H - 22*mm, 'ЗАГОЛОВОК')

# Draw text (left-aligned)
c.setFont('DJV', 9)
c.setFillColor(HexColor('#333333'))
c.drawString(M, H - 40*mm, 'Текст')

# Save
c.save()
```

## Manual text wrapping

Reportlab has no `multi_cell`. Wrap manually:

```python
def draw_flow_text(c, x, y, text, font='DJV', size=9, color=None, max_w=None):
    if color is None:
        color = HexColor('#333333')
    c.setFont(font, size)
    c.setFillColor(color)
    width = max_w or (W - 2*M)
    
    words = text.split(' ')
    lines = []
    line = ''
    for word in words:
        test = line + (' ' if line else '') + word
        if c.stringWidth(test, font, size) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    
    lh = 5.5 * mm
    for line in lines:
        c.drawString(x, y, line)
        y -= lh
    return y  # bottom y after drawing
```

## New page

```python
c.showPage()
```

## Colors

```python
from reportlab.lib.colors import HexColor
DARK = HexColor('#2C3E50')
AMBER = HexColor('#E67E22')
```

## Table pattern

Draw table as colored rectangles + text:

```python
col_w = [50*mm, 35*mm, 35*mm]
col_x = [M]; [col_x.append(col_x[-1] + w) for w in col_w[:-1]]

# Header
c.setFillColor(HexColor('#2C3E50'))
c.rect(M, y, sum(col_w), 7*mm, fill=1, stroke=0)
for h, cx, cw in zip(headers, col_x, col_w):
    c.setFont('DJVb', 7)
    c.setFillColor(HexColor('#FFFFFF'))
    c.drawString(cx + 2*mm, y + 2*mm, h)

# Data rows with zebra striping
for ri, row in enumerate(rows):
    bg = HexColor('#F5F7FA') if ri % 2 == 0 else HexColor('#FFFFFF')
    c.setFillColor(bg)
    c.rect(M, y - 7*mm, sum(col_w), 7*mm, fill=1, stroke=0)
    ...
    y -= 7*mm
```

## Install

```bash
uv run --with reportlab python3 script.py
```
