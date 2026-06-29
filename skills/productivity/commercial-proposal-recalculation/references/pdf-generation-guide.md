# PDF Generation Guide for fpdf2 with Cyrillic

## Quick Reference

```python
import os, sys
sys.path.insert(0, '/tmp/pdf_venv/lib/python3.13/site-packages')
from fpdf import FPDF

FONT_DIR = '/usr/share/fonts/truetype/dejavu'

class PDF(FPDF):
    def __init__(self):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.add_font('DejaVu', '', os.path.join(FONT_DIR, 'DejaVuSans.ttf'))
        self.add_font('DejaVu', 'B', os.path.join(FONT_DIR, 'DejaVuSans-Bold.ttf'))
        self.add_font('DejaVuMono', '', os.path.join(FONT_DIR, 'DejaVuSansMono.ttf'))
        self.add_font('DejaVuMono', 'B', os.path.join(FONT_DIR, 'DejaVuSansMono-Bold.ttf'))

    def header(self):
        self.set_font('DejaVu', 'B', 10)
        self.cell(0, 5, 'Заголовок', align='L')
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', '', 7)
        self.cell(0, 10, f'Страница {self.page_no()}/{{nb}}', align='C')
```

## Key Points

### Fonts
- **DO NOT use Helvetica/Courier** — they don't support Cyrillic
- Use **DejaVuSans** (from `/usr/share/fonts/truetype/dejavu/`)
- DejaVuSans has NO Italic style — never use `'I'` as style, use `''` (regular) instead
- The `uni=True` parameter is deprecated since fpdf2 v2.5.1 — omit it

### Table Layout
- Calculate column widths to fit A4 (210mm total width)
- Set left margin to center the table: `left_margin = (210 - table_w) / 2`
- Highlight changed rows with `set_fill_color(255, 255, 180)` (yellow)
- Highlight total row with `set_fill_color(200, 200, 255)` (light blue)
- Page break check: `if pdf.get_y() + h > 265: pdf.add_page()`
- Repeat table headers after page break

### Running
```bash
python3 -m venv /tmp/pdf_venv
/tmp/pdf_venv/bin/pip install fpdf2
/tmp/pdf_venv/bin/python3 /opt/data/generate_kp.py
```

### Common Issues
- **Permission denied on pip install:** system venv is protected → use `/tmp/pdf_venv`
- **FPDFException: Undefined font:** you used 'I' style on DejaVu → change to ''
- **UnicodeEncodeError:** you used Helvetica for Cyrillic text → use DejaVu
- **'\n' missing glyph warning:** non-critical, caused by newlines in cell text
