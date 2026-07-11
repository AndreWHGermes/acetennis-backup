#!/tmp/docxenv/bin/python
"""Strip all empty paragraphs to max 1, prevent bad page orphans."""

from docx import Document
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)

for fname in ['Договор_Абсолют_заполненный.docx', 'Приложения_Абсолют_заполненные.docx']:
    path = '/opt/data/cache/documents/' + fname
    doc = Document(path)
    body = doc.element.body
    ps = list(body.iterchildren(w('p')))
    
    # Phase 1: reduce all consecutive empty paras to max 1
    to_remove = []
    i = 0
    while i < len(ps):
        texts = list(ps[i].itertext())
        if not any(t.strip() for t in texts):
            run_start = i
            run_end = i
            while run_end < len(ps):
                next_texts = list(ps[run_end].itertext())
                if any(t.strip() for t in next_texts):
                    break
                run_end += 1
            run_len = run_end - run_start
            if run_len >= 2:
                # Keep 1, remove rest
                for j in range(run_start + 1, run_end):
                    to_remove.append(ps[j])
            i = run_end
        else:
            i += 1
    
    for p in to_remove:
        try:
            body.remove(p)
        except:
            pass
    
    removed = len(to_remove)
    
    # Phase 2: Add keepWithNext to section headings
    headings = ['Предмет Договора', 'Обязательства Сторон', 'Порядок сдачи-приёмки',
                'Цена Договора', 'Качество и гарантии', 'Ответственность Сторон',
                'Срок действия Договора', 'Разрешение споров', 'Заключительные положения',
                'Приложения', 'Реквизиты и подписи', 'Подрядчик обязуется:',
                'Заказчик обязуется:', 'Приложение №']
    
    ps2 = list(body.iterchildren(w('p')))
    for p in ps2:
        texts = list(p.itertext())
        text = ' '.join(t.strip() for t in texts if t.strip())
        if any(h in text for h in headings):
            pPr = p.find(w('pPr'))
            if pPr is None:
                pPr = etree.SubElement(p, w('pPr'))
            # keepWithNext
            kwn = pPr.find(w('keepWithNext'))
            if kwn is None:
                kwn = etree.SubElement(pPr, w('keepNext'))
            # keepLines
            kl = pPr.find(w('keepLines'))
            if kl is None:
                kl = etree.SubElement(pPr, w('keepLines'))
    
    # Phase 3: Add keepNext to first paragraph after each empty para
    # (so text doesn't orphan from its heading)
    
    doc.save(path)
    print(f'{fname}: removed {removed} empty paras, added keep controls')

# Verify
for fname in ['Договор_Абсолют_заполненный.docx', 'Приложения_Абсолют_заполненные.docx']:
    d = Document('/opt/data/cache/documents/' + fname)
    empty = sum(1 for p in d.paragraphs if not p.text.strip())
    print(f'{fname}: {len(d.paragraphs)}p, {len(d.tables)}t, empty={empty}')
