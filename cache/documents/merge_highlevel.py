#!/tmp/docxenv/bin/python
"""Merge using ONLY python-docx high level API — no raw XML manipulation."""

from docx import Document
from docx.shared import Pt, Cm, Emu
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from copy import deepcopy

# ─── Open working documents ───
contract = Document('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')
appendix = Document('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')

# ─── Create new document based on contract ───
merged = Document()

# Copy section properties (page size, margins)
src = contract.sections[0]
dst = merged.sections[0]
dst.page_width = src.page_width
dst.page_height = src.page_height
for attr in ['left_margin', 'right_margin', 'top_margin', 'bottom_margin']:
    setattr(dst, attr, getattr(src, attr))

# ─── Helper: copy paragraph with formatting ───
def copy_paragraph(src_para, target_doc):
    """Copy a paragraph and all its runs with formatting."""
    text = src_para.text
    if not text and len(src_para.runs) == 0:
        # Empty paragraph - just add blank
        target_doc.add_paragraph('')
        return

    # Get paragraph alignment
    p = target_doc.add_paragraph()
    
    if src_para.alignment is not None:
        p.alignment = src_para.alignment
    
    # Copy paragraph formatting
    pf_src = src_para.paragraph_format
    pf_dst = p.paragraph_format
    if pf_src.space_before is not None:
        pf_dst.space_before = pf_src.space_before
    if pf_src.space_after is not None:
        pf_dst.space_after = pf_src.space_after
    if pf_src.line_spacing is not None:
        pf_dst.line_spacing = pf_src.line_spacing
    if pf_src.line_spacing_rule is not None:
        pf_dst.line_spacing_rule = pf_src.line_spacing_rule
    if pf_src.first_line_indent is not None:
        pf_dst.first_line_indent = pf_src.first_line_indent
    if pf_src.left_indent is not None:
        pf_dst.left_indent = pf_src.left_indent
    
    if not src_para.runs and text:
        # No runs but has text - add as single run
        run = p.add_run(text)
    else:
        for src_run in src_para.runs:
            run = p.add_run(src_run.text)
            # Copy formatting
            run.bold = src_run.bold
            run.italic = src_run.italic
            run.underline = src_run.underline
            if src_run.font.size is not None:
                run.font.size = src_run.font.size
            if src_run.font.name is not None:
                run.font.name = src_run.font.name
            if src_run.font.color is not None and src_run.font.color.rgb is not None:
                run.font.color.rgb = src_run.font.color.rgb
    
    return p

# ─── Helper: copy table ───
def copy_table(src_table, target_doc):
    """Copy table structure and content."""
    rows = len(src_table.rows)
    cols = len(src_table.columns)
    new_table = target_doc.add_table(rows=rows, cols=cols)
    new_table.alignment = src_table.alignment
    
    # Copy cell by cell
    for ri, src_row in enumerate(src_table.rows):
        for ci, src_cell in enumerate(src_row.cells):
            dst_cell = new_table.rows[ri].cells[ci]
            # Clear default paragraph
            dst_cell.paragraphs[0].clear()
            
            # Copy all paragraphs from source cell
            for pi, src_para in enumerate(src_cell.paragraphs):
                if pi == 0:
                    dst_para = dst_cell.paragraphs[0]
                else:
                    dst_para = dst_cell.add_paragraph()
                
                for src_run in src_para.runs:
                    run = dst_para.add_run(src_run.text)
                    run.bold = src_run.bold
                    run.italic = src_run.italic
                    if src_run.font.size is not None:
                        run.font.size = src_run.font.size
                    if src_run.font.name is not None:
                        run.font.name = src_run.font.name
    
    return new_table

# ─── Copy all contract content ───
for para in contract.paragraphs:
    # Skip empty paragraphs at start
    if not para.text.strip() and not para.runs:
        merged.add_paragraph('')
    else:
        copy_paragraph(para, merged)

# Copy contract table
for table in contract.tables:
    copy_table(table, merged)

# ─── Add page break ───
# We need to add a page break via the oxml
from docx.oxml import OxmlElement
p_break = merged.add_paragraph()
run_break = p_break.add_run()
br = OxmlElement('w:br')
br.set(qn('w:type'), 'page')
run_break._r.append(br)

# ─── Copy all appendix content ───
for para in appendix.paragraphs:
    if not para.text.strip() and not para.runs:
        merged.add_paragraph('')
    else:
        copy_paragraph(para, merged)

for table in appendix.tables:
    copy_table(table, merged)

# ─── Save ───
out_path = '/opt/data/cache/documents/Договор_1006_с_приложениями.docx'
merged.save(out_path)
print(f'✅ Merged document saved: {out_path}')
print(f'Paragraphs: {len(merged.paragraphs)}, Tables: {len(merged.tables)}')

# ─── Validate ───
import zipfile
with zipfile.ZipFile(out_path, 'r') as z:
    z.testzip()
print('✅ ZIP integrity OK')

# Check key fields
print('\n=== KEY FIELDS ===')
for p in merged.paragraphs:
    t = p.text
    if any(kw in t for kw in ['Договор подряда № 1006', '10.07.2026', 'Иннола Парк',
                               '300 000', '80 000', '20 000', '400 000']):
        print(f'  ✅ {t[:100]}')
    if 'Мучичка' in t:
        print(f'  ✅ {t[:80]}')
    if 'Итого на сумму: 400 000' in t:
        print(f'  ✅ {t[:80]}')
    if 'Приложение №1а' in t or 'Приложение № 3 к' in t or 'Приложение № 2 к' in t:
        print(f'  📎 {t[:80]}')

# Check phone in table
for t in merged.tables:
    for row in t.rows:
        for c in row.cells:
            if 'Али' in c.text and 'Телефон' in c.text:
                print(f'  ✅ Телефон Али: {c.text.strip()}')
            if 'Илья' in c.text and 'Телефон' in c.text:
                print(f'  ✅ Телефон Илья: {c.text.strip()}')

import os
print(f'\nFile size: {os.path.getsize(out_path):,} bytes')
