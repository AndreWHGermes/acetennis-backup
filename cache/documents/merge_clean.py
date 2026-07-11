#!/tmp/docxenv/bin/python
"""Clean merge from original working files - one shot, no intermediate saves."""
import zipfile, io, os, shutil
from xml.etree import ElementTree as ET
from copy import deepcopy

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
CT = '{http://schemas.openxmlformats.org/package/2006/content-types}'
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'

def parse_xml(data):
    return ET.fromstring(data)

def serialize_xml(elem):
    return ET.tostring(elem, encoding='unicode', xml_declaration=True)

# Load both working DOCX files
contract_path = '/opt/data/cache/documents/Договор_Абсолют_заполненный.docx'
appendix_path = '/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx'

with zipfile.ZipFile(contract_path, 'r') as zc:
    contract_data = {name: zc.read(name) for name in zc.namelist()}
with zipfile.ZipFile(appendix_path, 'r') as za:
    appendix_data = {name: za.read(name) for name in za.namelist()}

# Parse document.xml from both
contract_doc = parse_xml(contract_data['word/document.xml'])
appendix_doc = parse_xml(appendix_data['word/document.xml'])

# Get contract body
contract_body = contract_doc.find(f'{W}body')
appendix_body = appendix_doc.find(f'{W}body')

# Find section properties in appendix body and remove them
appendix_sectPr = appendix_body.find(f'{W}sectPr')
if appendix_sectPr is not None:
    appendix_body.remove(appendix_sectPr)

# Add page break after contract content 
page_break = ET.fromstring(
    f'<w:p xmlns:w="{W[1:-1]}"><w:r><w:br w:type="page"/></w:r></w:p>'
)
contract_body.append(page_break)

# Copy appendix paragraphs and tables into contract body
for child in list(appendix_body):
    contract_body.append(deepcopy(child))

# Write updated document.xml
doc_xml = serialize_xml(contract_doc)

# Build output zip
out_path = '/opt/data/cache/documents/Договор_1006_с_приложениями.docx'
with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as zout:
    for name, data in contract_data.items():
        if name == 'word/document.xml':
            zout.writestr(name, doc_xml)
        else:
            zout.writestr(name, data)

# Validate
with zipfile.ZipFile(out_path, 'r') as z:
    z.testzip()
    
from docx import Document
doc = Document(out_path)
print(f'✅ Merged: {len(doc.paragraphs)} paragraphs, {len(doc.tables)} tables')

# Quick key-field check
checks = {'1006': False, '10.07.2026': False, 'Иннола': False, '400 000': False,
          '300 000': False, '80 000': False, '20 000': False, 'Али': False,
          'Илья': False, 'Мучичка': False}
for p in doc.paragraphs:
    for k in checks:
        if k in p.text:
            checks[k] = True
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            for k in checks:
                if k in c.text:
                    checks[k] = True
for k, v in checks.items():
    print(f'  {'✅' if v else '❌'} {k}')

# Check Приложения sections
app_count = sum(1 for p in doc.paragraphs if 'Приложение №' in p.text)
print(f'  Приложения: {app_count}')

import os
print(f'  File size: {os.path.getsize(out_path)} bytes')
