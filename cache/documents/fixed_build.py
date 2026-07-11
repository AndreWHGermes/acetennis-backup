#!/tmp/docxenv/bin/python
"""Fix doubled text in w:t elements, then merge sentences."""
from docx import Document
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)

def deduplicate_template(path):
    """Fix doubled words in w:t elements of all paragraphs."""
    d = Document(path)
    for p in d.element.body.iter(w('t')):
        txt = p.text or ''
        if len(txt) >= 2 and len(txt) % 2 == 0:
            half = len(txt) // 2
            if txt[:half] == txt[half:]:
                p.text = txt[:half]
    d.save(path)
    return d

def merge_paras(body, f1, f2):
    ps = list(body.iterchildren(w('p')))
    p1 = p2 = None
    p1i = p2i = -1
    for i, p in enumerate(ps):
        txt = ''.join(p.itertext())
        if f1 in txt and p1 is None: p1, p1i = p, i
        if f2 in txt and p2 is None: p2, p2i = p, i
    if p1 is None or p2 is None: return False
    if p1i > p2i: p1, p2, p1i, p2i = p2, p1, p2i, p1i
    t1 = ''.join(p1.itertext()).strip()
    t2 = ''.join(p2.itertext()).strip()
    pPr = p1.find(w('pPr'))
    p1.clear()
    if pPr is not None: p1.append(pPr)
    r = etree.SubElement(p1, w('r'))
    t = etree.SubElement(r, w('t'))
    merged = t1.rstrip(',;. ') + ', ' + t2[0].lower() + t2[1:] if t2 else t1
    t.text = merged
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    for j in range(p1i + 1, p2i + 1):
        try:
            body.remove(ps[j])
        except:
            pass
    return True

# ─── STEP 1: Fix template, generate, fix output ───
deduplicate_template('/opt/data/cache/documents/doc_e268c972b68d_Договор с реквизитами  (2).docx')

import subprocess
subprocess.run(['/tmp/docxenv/bin/python', '/opt/data/cache/documents/final_gen.py'], capture_output=True)

# ─── STEP 2: Deduplicate generated output ───
for fn in ['Договор_1006.docx', 'Приложения_1006.docx']:
    deduplicate_template(f'/opt/data/cache/documents/{fn}')

# ─── STEP 3: Merge sentences ───
d = Document('/opt/data/cache/documents/Договор_1006.docx')
body = d.element.body
merge_paras(body, 'доставки на Объект и', 'осуществить доставку в согласованный')
merge_paras(body, 'точки подключения к источнику электроэнергии', 'обязуется оплатить аренду генератора')

# Remove 3+ empty
ps = list(body.iterchildren(w('p')))
to_remove = []
i = 0
while i < len(ps):
    if not any(t.strip() for t in ps[i].itertext()):
        j = i + 1
        while j < len(ps) and not any(t.strip() for t in ps[j].itertext()): j += 1
        if j - i >= 3:
            for k in range(i + 1, j): to_remove.append(ps[k])
        i = j
    else: i += 1
for p in to_remove:
    try:
        body.remove(p)
    except:
        pass

# Table fixes
t = d.tables[0]
for row in t.rows:
    trPr = row._tr.find(w('trPr'))
    if trPr is not None:
        th = trPr.find(w('trHeight'))
        if th is not None: th.set(w('val'), '0'); th.set(w('rule'), 'atLeast')
tblPr = t._tbl.find(w('tblPr'))
if tblPr is not None:
    tw = tblPr.find(w('tblW'))
    if tw is not None: tw.set(w('w'), '9638'); tw.set(w('type'), 'dxa')

d.save('/opt/data/cache/documents/Договор_1006.docx')

# ─── STEP 4: Fix appendices ───
d2 = Document('/opt/data/cache/documents/Приложения_1006.docx')
body2 = d2.element.body

for elem in list(body2.iter()):
    if elem.tag == w('br') and elem.get(w('type')) == 'column':
        parent = elem.getparent()
        if parent is not None: parent.remove(elem)

for t2 in d2.tables:
    for row in t2.rows:
        trPr = row._tr.find(w('trPr'))
        if trPr is not None:
            th = trPr.find(w('trHeight'))
            if th is not None: th.set(w('val'), '0'); th.set(w('rule'), 'atLeast')
    tblPr = t2._tbl.find(w('tblPr'))
    if tblPr is not None:
        tw = tblPr.find(w('tblW'))
        if tw is not None: tw.set(w('w'), '9500'); tw.set(w('type'), 'dxa')

for p in body2.iterchildren(w('p')):
    if not any(t.strip() for t in p.itertext()):
        pPr = p.find(w('pPr'))
        if pPr is not None:
            sp = pPr.find(w('spacing'))
            if sp is not None: sp.set(w('before'), '0'); sp.set(w('after'), '0')

d2.save('/opt/data/cache/documents/Приложения_1006.docx')

# ═══ VERIFY ═══
for name in ['Договор_1006.docx', 'Приложения_1006.docx']:
    d = Document(f'/opt/data/cache/documents/{name}')
    body = d.element.body
    ok = True
    
    # Check for garbled text
    for p in d.paragraphs:
        if any(g in p.text for g in ['НеНе', 'рабохрабочих', 'днейдней', 'сс  ', 'ии,', 'ии ']):
            if 'доставки' in p.text or len(p.text) > 30:
                print(f'❌ {name}: GARBLED: {p.text[:60]}')
                ok = False
        if 'доставки на Объект' in p.text:
            c = p.text.count('осуществить доставку')
            if c != 1:
                print(f'❌ {name}: {c}x осуществить доставку')
                ok = False
            else:
                print(f'✅ {name}: Merge OK (1x)')
    
    cols = len([e for e in body.iter() if e.tag == w('br') and e.get(w('type')) == 'column'])
    empty = sum(1 for p in d.paragraphs if not p.text.strip())
    print(f'  {len(d.paragraphs)}p, {empty}e, {cols}colbr {"✅" if ok else "❌"}')
