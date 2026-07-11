#!/tmp/docxenv/bin/python
"""Fix doubled words in the original contract template."""
from docx import Document
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)

path = '/opt/data/cache/documents/doc_e268c972b68d_Договор с реквизитами  (2).docx'
d = Document(path)
body = d.element.body

fixed_count = 0
for p in body.iter():
    # Only process w:t elements that are direct children of w:r
    if p.tag == w('t'):
        txt = p.text or ''
        if len(txt) >= 2 and len(txt) % 2 == 0:
            half = len(txt) // 2
            if txt[:half] == txt[half:]:
                p.text = txt[:half]
                fixed_count += 1

d.save(path)
print(f'Fixed {fixed_count} doubled text elements')

# Verify
d2 = Document(path)
body2 = d2.element.body
for p in body2.iterchildren(w('p')):
    txt = ''.join(p.itertext())
    if 'доставки на Объект' in txt:
        print(f'Text: {txt[:200]}')
        # Check for remaining doubles
        remaining = 0
        for t_elem in p.iter():
            if t_elem.tag == w('t'):
                txt2 = t_elem.text or ''
                if len(txt2) >= 2 and len(txt2) % 2 == 0:
                    half = len(txt2) // 2
                    if txt2[:half] == txt2[half:]:
                        remaining += 1
                        print(f'  REMAINING: {repr(txt2)}')
        if remaining == 0:
            print(f'  ✅ No remaining doubles')
