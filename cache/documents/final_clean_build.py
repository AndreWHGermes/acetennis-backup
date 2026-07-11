#!/tmp/docxenv/bin/python
"""Clean build: merge sentences, fix tables, remove breaks."""
from docx import Document
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)

def merge_paras(body, f1, f2):
    ps = list(body.iterchildren(w('p')))
    p1 = p2 = None
    p1i = p2i = -1
    for i, p in enumerate(ps):
        txt = ''.join(p.itertext())
        if f1 in txt and p1 is None: p1, p1i = p, i
        if f2 in txt and p2 is None: p2, p2i = p, i
    if p1 is None or p2 is None or p1i == p2i:
        print(f'  Cannot merge: p1={p1i}, p2={p2i}')
        return False
    if p1i > p2i:
        p1, p2, p1i, p2i = p2, p1, p2i, p1i
    t1 = ''.join(p1.itertext()).strip()
    t2 = ''.join(p2.itertext()).strip()
    # Keep pPr if any
    pPr = p1.find(w('pPr'))
    p1.clear()
    if pPr is not None: p1.append(pPr)
    r = etree.SubElement(p1, w('r'))
    t = etree.SubElement(r, w('t'))
    merged = t1.rstrip(',; ') + ', ' + t2[0].lower() + t2[1:] if t2 else t1
    t.text = merged
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    # Remove intermediate paragraphs (including p2)
    for j in range(p1i + 1, p2i + 1):
        try: body.remove(ps[j])
        except: pass
    return True

# ─── CONTRACT ───
d = Document('/opt/data/cache/documents/Договор_1006.docx')
body = d.element.body

merge_paras(body, 'доставки на Объект и', 'осуществить доставку в согласованный')
merge_paras(body, 'точки подключения к источнику электроэнергии', 'обязуется оплатить аренду генератора')

# Remove 3+ consecutive empty paragraphs
ps = list(body.iterchildren(w('p')))
to_remove = []
i = 0
while i < len(ps):
    texts = list(ps[i].itertext())
    if not any(t.strip() for t in texts):
        j = i + 1
        while j < len(ps) and not any(t.strip() for t in ps[j].itertext()):
            j += 1
        if j - i >= 3:
            for k in range(i + 1, j):
                to_remove.append(ps[k])
        i = j
    else:
        i += 1
for p in to_remove:
    try: body.remove(p)
    except: pass

# Reset table row heights
t = d.tables[0]
for row in t.rows:
    trPr = row._tr.find(w('trPr'))
    if trPr is not None:
        th = trPr.find(w('trHeight'))
        if th is not None:
            th.set(w('val'), '0')
            th.set(w('rule'), 'atLeast')
tblPr = t._tbl.find(w('tblPr'))
if tblPr is not None:
    tw = tblPr.find(w('tblW'))
    if tw is not None:
        tw.set(w('w'), '9638')
        tw.set(w('type'), 'dxa')

d.save('/opt/data/cache/documents/Договор_1006.docx')
print('✅ Contract done')

# ─── APPENDICES ───
d2 = Document('/opt/data/cache/documents/Приложения_1006.docx')
body2 = d2.element.body

# Remove all column break elements
removed_br = 0
for elem in list(body2.iter()):
    if elem.tag == w('br') and elem.get(w('type')) == 'column':
        parent = elem.getparent()
        if parent is not None:
            parent.remove(elem)
            removed_br += 1
print(f'✅ Removed {removed_br} column breaks')

# Reset table row heights + widths
for t2 in d2.tables:
    for row in t2.rows:
        trPr = row._tr.find(w('trPr'))
        if trPr is not None:
            th = trPr.find(w('trHeight'))
            if th is not None:
                th.set(w('val'), '0')
                th.set(w('rule'), 'atLeast')
    tblPr = t2._tbl.find(w('tblPr'))
    if tblPr is not None:
        tw = tblPr.find(w('tblW'))
        if tw is not None:
            tw.set(w('w'), '9500')
            tw.set(w('type'), 'dxa')

# Reset spacing on empty paragraphs
for p in body2.iterchildren(w('p')):
    if not any(t.strip() for t in p.itertext()):
        pPr = p.find(w('pPr'))
        if pPr is not None:
            sp = pPr.find(w('spacing'))
            if sp is not None:
                sp.set(w('before'), '0')
                sp.set(w('after'), '0')

d2.save('/opt/data/cache/documents/Приложения_1006.docx')
print('✅ Appendices done')

# ═══ VERIFY ═══
for name in ['Договор_1006.docx', 'Приложения_1006.docx']:
    d = Document('/opt/data/cache/documents/' + name)
    body = d.element.body
    empty = sum(1 for p in d.paragraphs if not p.text.strip())
    ok = True
    for p in d.paragraphs:
        if 'НеНе' in p.text or 'рабохрабочих' in p.text:
            ok = False
        if 'доставки на Объект' in p.text:
            c = p.text.count('осуществить доставку')
            marker = '' if c == 1 else ' ❌'
            print(f'  Merge: {c}x {marker}')
    cols = len([e for e in body.iter() if e.tag == w('br') and e.get(w('type')) == 'column'])
    print(f'{name}: {len(d.paragraphs)}p, {empty}e, {cols}colbr {"✅" if ok else "❌"}')
