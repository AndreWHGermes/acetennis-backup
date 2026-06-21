#!/usr/bin/env python3
"""Convert .docx → .pdf using python-docx + fpdf2. No LibreOffice needed.
Usage:
    uv run --with python-docx --with fpdf2 python3 docx_to_pdf.py input.docx [output.pdf]

Works on servers without LibreOffice. Requires DejaVu fonts (apt: fonts-dejavu-core).
Preserves: bold, centering, font sizing, blank-line separators.
Adds: signature table at the end (2-column grid: Client / Contractor).
"""

import sys, os
from fpdf import FPDF
from docx import Document


class DocxPDF(FPDF):
    FONT_DIRS = [
        '/usr/share/fonts/truetype/dejavu',
        '/usr/share/fonts/truetype/liberation',
        '/usr/share/fonts/truetype/freefont',
    ]

    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.set_auto_page_break(True, 20)
        self._load_fonts()

    def _load_fonts(self):
        """Find and register a Cyrillic-capable font pair."""
        for d in self.FONT_DIRS:
            sans = os.path.join(d, 'DejaVuSans.ttf')
            sans_bold = os.path.join(d, 'DejaVuSans-Bold.ttf')
            if os.path.isfile(sans) and os.path.isfile(sans_bold):
                self.add_font('F', '', sans)
                self.add_font('F', 'B', sans_bold)
                self.font_name = 'F'
                return
        # Fallback: try Liberation Sans
        for d in self.FONT_DIRS:
            sans = os.path.join(d, 'LiberationSans-Regular.ttf')
            sans_bold = os.path.join(d, 'LiberationSans-Bold.ttf')
            if os.path.isfile(sans) and os.path.isfile(sans_bold):
                self.add_font('F', '', sans)
                self.add_font('F', 'B', sans_bold)
                self.font_name = 'F'
                return
        raise RuntimeError(
            "No Cyrillic font found. Install: apt install fonts-dejavu-core"
        )

    def para(self, text, bold=False, size=11, align='L', space_after=4):
        style = 'B' if bold else ''
        self.set_font(self.font_name, style, size)
        self.multi_cell(0, size * 0.5, text, align=align)
        self.ln(space_after * 0.3)

    def blank_line(self):
        self.ln(2)

    def sig_table(self, client_name='_________________________',
                  contractor_name='Бочаров И.А.'):
        """Add signature grid: Client left, Contractor right."""
        self.ln(8)
        self.set_font(self.font_name, 'B', 11)
        self.cell(85, 8, 'Заказчик:', border=1, align='C')
        self.cell(10, 8, '')
        self.cell(85, 8, 'Исполнитель:', border=1, align='C')
        self.ln(8)
        self.set_font(self.font_name, '', 10)
        self.cell(85, 35, '', border=1)
        self.cell(10, 35, '')
        self.cell(85, 35, '', border=1)
        self.ln(35)
        self.cell(85, 8, '_____________', align='C')
        self.cell(10, 8, '')
        self.cell(85, 8, '_____________', align='C')
        self.ln(8)
        self.cell(85, 8, f'/ {client_name} /', align='C')
        self.cell(10, 8, '')
        self.cell(85, 8, f'/ {contractor_name} /', align='C')


def convert(docx_path, pdf_path=None):
    if pdf_path is None:
        pdf_path = os.path.splitext(docx_path)[0] + '.pdf'

    doc = Document(docx_path)
    pdf = DocxPDF()
    pdf.add_page()

    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            pdf.blank_line()
            continue

        is_bold = any(r.bold for r in p.runs) if p.runs else False
        is_center = p.alignment is not None and 'CENTER' in str(p.alignment)
        align = 'C' if is_center else 'L'

        # Heuristic sizing
        if is_bold and is_center and len(text) < 50:
            size = 14  # title
        elif is_bold and is_center:
            size = 11
        elif 'Итого' in text:
            size = 11
        else:
            size = 10

        sa = 4
        if is_bold and ('Стороны' in text or 'Комплектация' in text):
            sa = 8
        elif 'Итого с учетом' in text:
            sa = 12

        pdf.para(text, bold=is_bold, size=size, align=align, space_after=sa)

    pdf.sig_table()
    pdf.output(pdf_path)
    return pdf_path


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: uv run --with python-docx --with fpdf2 python3 {sys.argv[0]} input.docx [output.pdf]")
        sys.exit(1)
    out = convert(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f'✅ {out}')
