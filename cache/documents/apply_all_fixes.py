#!/tmp/docxenv/bin/python
"""Apply ALL fixes to both files — no raw XML text manipulation."""

from docx import Document
from docx.shared import Pt, Cm
from lxml import etree
from copy import deepcopy

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)

# ═══════════════════════════════════════════════════════════════════════
# 1. CONTRACT
# ═══════════════════════════════════════════════════════════════════════
d = Document('/opt/data/cache/documents/Договор_1006.docx')
body = d.element.body

# Find paragraphs by text
ps = list(body.iterchildren(w('p')))

def find_para(body, fragment):
    """Find paragraph element containing text fragment."""
    for p in body.iterchildren(w('p')):
        if fragment in ''.join(p.itertext()):
            return p
    return None

# Merge: "доставки на Объект и" + empty + "осуществить доставку"
p_merge = find_para(body, 'доставки на Объект и')
p_target = find_para(body, 'осуществить доставку в согласованный')

if p_merge is not None and p_target is not None:
    # Get text from target
    target_text = ''.join(p_target.itertext()).strip()
    
    # Append target text to p_merge's last run
    runs = list(p_merge.iterchildren(w('r')))
    if runs:
        last_run = runs[-1]
        last_t = last_run.find(w('t'))
        if last_t is not None:
            # Check if last text ends with 'и'
            curr = last_t.text or ''
            last_t.text = curr + ' ' + target_text
    
    # Remove target paragraph and any empty paragraphs between
    in_range = False
    to_remove = []
    for p in body.iterchildren(w('p')):
        if p == p_merge:
            in_range = True
            continue
        if p == p_target:
            to_remove.append(p_target)
            break
        if in_range:
            to_remove.append(p)
    
    for p in reversed(to_remove):
        try:
            body.remove(p)
        except:
            pass
    print('✅ Merged: доставки на Объект и...осуществить доставку')

# Merge: "наличие точки подключения" + empty + "обязуется оплатить"
p_merge2 = find_para(body, 'наличие точки подключения к источнику электроэнергии')
p_target2 = find_para(body, 'обязуется оплатить аренду генератора')

if p_merge2 is not None and p_target2 is not None:
    target_text = ''.join(p_target2.itertext()).strip()
    
    runs = list(p_merge2.iterchildren(w('r')))
    if runs:
        last_run = runs[-1]
        last_t = last_run.find(w('t'))
        if last_t is not None:
            curr = last_t.text or ''
            last_t.text = curr + ' ' + target_text.lstrip()
    
    in_range = False
    to_remove = []
    for p in body.iterchildren(w('p')):
        if p == p_merge2:
            in_range = True
            continue
        if p == p_target2:
            to_remove.append(p_target2)
            break
        if in_range:
            to_remove.append(p)
    
    for p in reversed(to_remove):
        try:
            body.remove(p)
        except:
            pass
    print('✅ Merged: точка подключения...аренда генератора')

# Remove runs of 3+ empty paras (keep 1)
ps = list(body.iterchildren(w('p')))
to_remove = []
i = 0
while i < len(ps):
    texts = list(ps[i].itertext())
    if not any(t.strip() for t in texts):
        run_end = i + 1
        while run_end < len(ps) and not any(t.strip() for t in ps[run_end].itertext()):
            run_end += 1
        if run_end - i >= 3:
            for j in range(i + 1, run_end):
                to_remove.append(ps[j])
        i = run_end
    else:
        i += 1
for p in to_remove:
    try: body.remove(p)
    except: pass

# Table fixes
t = d.tables[0]
# Set all row heights to auto
for row in t.rows:
    trPr = row._tr.find(w('trPr'))
    if trPr is not None:
        th = trPr.find(w('trHeight'))
        if th is not None:
            th.set(w('val'), '0')
            th.set(w('rule'), 'atLeast')

# Set table width
tblPr = t._tbl.find(w('tblPr'))
if tblPr is not None:
    tw = tblPr.find(w('tblW'))
    if tw is not None:
        tw.set(w('w'), '9638')
        tw.set(w('type'), 'dxa')

d.save('/opt/data/cache/documents/Договор_1006.docx')
print('✅ Contract saved')

# ═══════════════════════════════════════════════════════════════════════
# 2. APPENDICES
# ═══════════════════════════════════════════════════════════════════════
d2 = Document('/opt/data/cache/documents/Приложения_1006.docx')
body2 = d2.element.body

# Remove ALL column break elements
removed = 0
for elem in list(body2.iter()):
    if elem.tag == w('br') and elem.get(w('type')) == 'column':
        parent = elem.getparent()
        if parent is not None:
            parent.remove(elem)
            removed += 1
print(f'✅ Removed {removed} column breaks')

# Reset all table row heights
for t in d2.tables:
    for row in t.rows:
        trPr = row._tr.find(w('trPr'))
        if trPr is not None:
            th = trPr.find(w('trHeight'))
            if th is not None:
                th.set(w('val'), '0')
                th.set(w('rule'), 'atLeast')
    # Fix table width
    tblPr = t._tbl.find(w('tblPr'))
    if tblPr is not None:
        tw = tblPr.find(w('tblW'))
        if tw is not None:
            tw.set(w('w'), '9500')
            tw.set(w('type'), 'dxa')

# Remove spacing on empty paragraphs
for p in body2.iterchildren(w('p')):
    texts = list(p.itertext())
    if not any(t.strip() for t in texts):
        pPr = p.find(w('pPr'))
        if pPr is not None:
            sp = pPr.find(w('spacing'))
            if sp is not None:
                sp.set(w('before'), '0')
                sp.set(w('after'), '0')

# Remove runs of 3+ empty paras
ps2 = list(body2.iterchildren(w('p')))
to_remove2 = []
i = 0
while i < len(ps2):
    texts = list(ps2[i].itertext())
    if not any(t.strip() for t in texts):
        run_end = i + 1
        while run_end < len(ps2) and not any(t.strip() for t in ps2[run_end].itertext()):
            run_end += 1
        if run_end - i >= 3:
            for j in range(i + 1, run_end):
                to_remove2.append(ps2[j])
        i = run_end
    else:
        i += 1
for p in to_remove2:
    try: body2.remove(p)
    except: pass
print(f'✅ Removed {len(to_remove2)} excess empty paras')

d2.save('/opt/data/cache/documents/Приложения_1006.docx')
print('✅ Appendices saved')

# ═══ VERIFY ═══════════════════════════════════════════
import os
for name in ['Договор_1006.docx', 'Приложения_1006.docx']:
    d = Document('/opt/data/cache/documents/' + name)
    body = d.element.body
    empty = sum(1 for p in d.paragraphs if not p.text.strip())
    
    # Check column breaks
    cols = len([e for e in body.iter() if e.tag == w('br') and e.get(w('type')) == 'column'])
    
    # Check row heights >200
    big_rows = 0
    for t in d.tables:
        for row in t.rows:
            trPr = row._tr.find(w('trPr'))
            if trPr is not None:
                th = trPr.find(w('trHeight'))
                if th is not None:
                    v = int(th.get(w('val'), '0'))
                    if v > 200:
                        big_rows += 1
    
    sz = os.path.getsize('/opt/data/cache/documents/' + name)
    
    # Check merged text
    ok_merge = True
    for p in d.paragraphs:
        if 'доставки на Объект и' in p.text and 'осуществить доставку' in p.text:
            print(f'  ✅ P merge OK')
        if 'НеНе' in p.text:
            ok_merge = False
    
    print(f'{name}: {len(d.paragraphs)}p, empty={empty}, colbr={cols}, tallrows={big_rows}, {sz:,}b {"✅" if ok_merge else "❌ GARBLED"}')
