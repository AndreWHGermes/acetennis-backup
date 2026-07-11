#!/tmp/docxenv/bin/python
"""Clean up excessive empty paragraphs and adjust spacing."""

from docx import Document
from docx.shared import Pt
from lxml import etree

doc = Document('/opt/data/cache/documents/Договор_1006_с_приложениями.docx')

nsmap = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

body = doc.element.body
paragraphs = list(body.iterchildren('{%s}p' % W))

# Remove runs of 3+ consecutive empty paragraphs
to_remove = []
consec = 0
start_idx = None

for i, p_elem in enumerate(paragraphs):
    texts = list(p_elem.itertext())
    has_text = any(t.strip() for t in texts)
    
    if not has_text:
        consec += 1
        if start_idx is None:
            start_idx = i
    else:
        if consec >= 3:
            keep = 0  # remove all
            idx = start_idx
            for _ in range(consec - keep):
                to_remove.append(paragraphs[idx])
                idx += 1
        consec = 0
        start_idx = None

if consec >= 3:
    keep = 1
    idx = start_idx
    for _ in range(consec - keep):
        to_remove.append(paragraphs[idx])
        idx += 1

for elem in to_remove:
    body.remove(elem)

print('Removed %d empty paragraphs' % len(to_remove))

# Adjust spacing
for p_elem in body.iterchildren('{%s}p' % W):
    texts = list(p_elem.itertext())
    text = ' '.join(t.strip() for t in texts if t.strip())
    
    pPr = p_elem.find('{%s}pPr' % W)
    if pPr is None:
        pPr = etree.SubElement(p_elem, '{%s}pPr' % W)
    
    spacing = pPr.find('{%s}spacing' % W)
    if spacing is None:
        spacing = etree.SubElement(pPr, '{%s}spacing' % W)
    
    if not text:
        spacing.set('{%s}before' % W, '0')
        spacing.set('{%s}after' % W, '0')
        spacing.set('{%s}line' % W, '200')
    
    elif any(h in text for h in ['Предмет Договора', 'Обязательства Сторон', 
                'Порядок сдачи-приёмки', 'Цена Договора', 'Качество и гарантии',
                'Ответственность Сторон', 'Срок действия Договора', 'Разрешение споров',
                'Заключительные положения', 'Приложения', 'Реквизиты и подписи',
                'Подрядчик обязуется:', 'Заказчик обязуется:', 'Приложение №']):
        spacing.set('{%s}before' % W, '240')
        spacing.set('{%s}after' % W, '60')
        spacing.set('{%s}line' % W, '276')
    
    elif len(text) > 20:
        spacing.set('{%s}before' % W, '20')
        spacing.set('{%s}after' % W, '20')
        spacing.set('{%s}line' % W, '260')
    
    else:
        spacing.set('{%s}before' % W, '0')
        spacing.set('{%s}after' % W, '0')

doc.save('/opt/data/cache/documents/Договор_1006_с_приложениями.docx')
print('Done. Paragraphs now: %d' % len(list(body.iterchildren('{%s}p' % W))))
