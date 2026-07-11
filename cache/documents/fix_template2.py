#!/tmp/docxenv/bin/python
"""Fix doubled text in contract template — clear element.text, keep only w:t children."""
from docx import Document
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

path = '/opt/data/cache/documents/doc_e268c972b68d_Договор с реквизитами  (2).docx'
d = Document(path)
body = d.element.body

# Clear element.text on all w:p and w:r elements
for p in body.iter(etree.Element):
    tag = p.tag.split('}')[-1] if '}' in p.tag else p.tag
    if tag in ('p', 'r'):
        if p.text is not None and p.text.strip():
            p.text = None
        if p.tail is not None and p.tail.strip():
            p.tail = None

d.save(path)
print('Template text cleaned')

# Verify with a read-back
d2 = Document(path)
body2 = d2.element.body
for p in body2.element.iter(etree.Element):
    if p.tag.split('}')[-1] == 'p':
        txt = ''.join(p.itertext())
        if 'доставки на Объект' in txt:
            words = txt.split()
            from collections import Counter
            dupes = [(w, c) for w, c in Counter(w for w in words if len(w) > 2).items() if c > 1]
            print(f'P text length: {len(txt)}')
            print(f'First 150: {txt[:150]}')
            if dupes:
                print(f'Dupes: {dupes[:5]}')
            else:
                print('✅ Clean')
            break
