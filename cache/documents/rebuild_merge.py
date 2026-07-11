#!/tmp/docxenv/bin/python
"""Rebuild merged document cleanly - no raw XML manipulation."""
from docx import Document
from docx.shared import Pt, Inches, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from copy import deepcopy
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

# Load sources
doc_contract = Document('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')
doc_appendix = Document('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')

# Start fresh with a copy of the contract
merged = Document()

# Copy section properties
src_section = doc_contract.sections[0]
dest_section = merged.sections[0]
dest_section.page_width = src_section.page_width
dest_section.page_height = src_section.page_height
dest_section.left_margin = src_section.left_margin
dest_section.right_margin = src_section.right_margin
dest_section.top_margin = src_section.top_margin
dest_section.bottom_margin = src_section.bottom_margin

# Copy numbering and styles from contract to merged
# import relevant XML
def copy_part(source_doc, target_doc, rel_type, part_attr):
    """Copy a part (styles, numbering, etc) from source to target."""
    source_part = getattr(source_doc.part, part_attr, None)
    if source_part is not None:
        target_part = getattr(target_doc.part, part_attr, None)
        if target_part is not None:
            # Replace the target element with source element
            target_part._element.clear()
            for child in source_part._element:
                target_part._element.append(deepcopy(child))

# Copy styles
copy_part(doc_contract, merged, None, 'styles_part')
copy_part(doc_contract, merged, None, 'numbering_part')

def copy_para_to(para, target_doc):
    """Copy a paragraph with all formatting."""
    new_p = deepcopy(para._element)
    target_doc.element.body.append(new_p)

def copy_table_to(table, target_doc):
    """Copy a table with all content."""
    new_tbl = deepcopy(table._tbl)
    target_doc.element.body.append(new_tbl)

def add_page_break_elem(target_doc):
    """Add a page break."""
    p = etree.SubElement(target_doc.element.body, '{%s}p' % W)
    r = etree.SubElement(p, '{%s}r' % W)
    br = etree.SubElement(r, '{%s}br' % W)
    br.set('{%s}type' % W, 'page')

# ─── Copy contract body (skip section properties) ───
target_body = merged.element.body

# Remove the initial empty paragraph that Document() creates
for child in list(target_body):
    target_body.remove(child)

for child in list(doc_contract.element.body):
    tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
    if tag in ('p', 'tbl'):
        new_elem = deepcopy(child)
        target_body.append(new_elem)
    elif tag == 'sectPr':
        # Keep section properties for the end
        pass

# ─── Add page break ───
add_page_break_elem(merged)

# ─── Copy appendix body ───
for child in list(doc_appendix.element.body):
    tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
    if tag in ('p', 'tbl'):
        new_elem = deepcopy(child)
        target_body.append(new_elem)
    elif tag == 'sectPr':
        pass

# ─── Add final section properties ───
target_body.append(deepcopy(doc_contract.element.body.find('{%s}sectPr' % W) or 
                             doc_contract.sections[0]._sectPr))

# ─── Save ───
out_path = '/opt/data/cache/documents/Договор_1006_с_приложениями.docx'
merged.save(out_path)
print('✅ Merged document saved')
print(f'Paragraphs: {len(merged.paragraphs)}, Tables: {len(merged.tables)}')

# Validate
import zipfile
try:
    with zipfile.ZipFile(out_path, 'r') as z:
        z.testzip()
    print('✅ ZIP integrity OK')
except Exception as e:
    print(f'❌ ZIP error: {e}')
