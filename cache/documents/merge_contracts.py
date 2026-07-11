#!/tmp/docxenv/bin/python
"""Merge contract + appendices into one clean DOCX."""

from docx import Document
from docx.shared import Pt, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from copy import deepcopy
import copy

# ─── Load both documents ───
doc1 = Document('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')
doc2 = Document('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')

# ─── Create merged document ───
merged = Document()

# Use doc1 as base — copy its body element by element
# We'll use the low-level XML approach

# First, copy the section properties (page size, margins)
from docx.oxml.ns import qn

# Copy section properties from doc1
sect_pr = doc1.sections[0]._sectPr
new_sect = merged.sections[0]
# Copy page dimensions
new_sect.page_width = doc1.sections[0].page_width
new_sect.page_height = doc1.sections[0].page_height

# Set margins
for margin_name in ['left', 'right', 'top', 'bottom']:
    setattr(new_sect, f'{margin_name}_margin', getattr(doc1.sections[0], f'{margin_name}_margin'))

# Helper: copy a paragraph to merged document
def copy_paragraph(para, target_doc, section=None):
    """Deep copy a paragraph and all its runs."""
    new_para = deepcopy(para._element)
    target_doc.element.body.append(new_para)
    # Re-return the new paragraph object for convenience
    return target_doc.paragraphs[-1]

def copy_table(table, target_doc):
    """Deep copy a table."""
    new_tbl = deepcopy(table._tbl)
    target_doc.element.body.append(new_tbl)

def add_page_break(target_doc):
    """Add a page break paragraph."""
    from docx.oxml import OxmlElement
    p = OxmlElement('w:p')
    r = OxmlElement('w:r')
    br = OxmlElement('w:br')
    br.set(qn('w:type'), 'page')
    r.append(br)
    p.append(r)
    target_doc.element.body.append(p)

# ─── Copy all content from doc1 ───
body1 = doc1.element.body
for child in list(body1):
    tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
    
    if tag == 'p':
        # Adjust spacing to avoid orphans
        new_para = deepcopy(child)
        merged.element.body.append(new_para)
    elif tag == 'tbl':
        new_tbl = deepcopy(child)
        merged.element.body.append(new_tbl)
    elif tag == 'sectPr':
        pass  # Skip original section properties
    elif tag == 'bookmarkStart' or tag == 'bookmarkEnd':
        pass  # Skip bookmarks

# ─── Add page break before appendices ───
add_page_break(merged)

# ─── Copy content from doc2 ───
body2 = doc2.element.body
for child in list(body2):
    tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
    
    if tag == 'p':
        new_para = deepcopy(child)
        merged.element.body.append(new_para)
    elif tag == 'tbl':
        new_tbl = deepcopy(child)
        merged.element.body.append(new_tbl)
    elif tag == 'sectPr':
        pass

# ─── Adjust spacing to prevent orphans ───
# Iterate all paragraphs - add some spacing
for para in merged.paragraphs:
    pf = para.paragraph_format
    text = para.text.strip()
    
    # Headings / section titles - add more space before
    if any(kw in text for kw in [
        'Предмет Договора', 'Обязательства Сторон', 
        'Порядок сдачи-приёмки работ', 'Цена Договора и порядок оплаты',
        'Качество и гарантии', 'Ответственность Сторон', 'Форс-мажор',
        'Срок действия Договора', 'Разрешение споров', 'Заключительные положения',
        'Приложения', 'Реквизиты и подписи Сторон',
        'Подрядчик обязуется:', 'Заказчик обязуется:',
        'Предмет Договора',
        'Приложение №'
    ]):
        if pf.space_before is None or pf.space_before < Pt(12):
            pf.space_before = Pt(12)
        if pf.space_after is None:
            pf.space_after = Pt(4)
    
    # Regular paragraphs - consistent spacing
    elif text and len(text) > 10:
        if pf.space_before is None:
            pf.space_before = Pt(2)
        if pf.space_after is None:
            pf.space_after = Pt(2)
    
    # Empty paragraphs - reduce to minimum
    elif not text:
        if pf.space_before is None or pf.space_before > Pt(4):
            pf.space_before = Pt(2)
        if pf.space_after is None or pf.space_after > Pt(4):
            pf.space_after = Pt(2)

# ─── Adjust tables: font size to prevent overflow ───
for ti, table in enumerate(merged.tables):
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    if run.font.size is None or run.font.size > Pt(9):
                        run.font.size = Pt(8)

# ─── Save ───
out_path = '/opt/data/cache/documents/Договор_1006_с_приложениями.docx'
merged.save(out_path)
print(f'✅ Merged: {out_path}')
print(f'Total paragraphs: {len(merged.paragraphs)}')
print(f'Total tables: {len(merged.tables)}')
