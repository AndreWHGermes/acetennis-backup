#!/tmp/docxenv/bin/python
"""
Build a clean contract from templates.
Usage: /tmp/docxenv/bin/python build_contract.py

Workflow:
1. fix_docx(template)           # strip element.text duplicates
2. generate(template)           # fill fields via python-docx API
3. fix_docx(output)             # strip element.text from output
4. merge_sentences() + table_fixes()
5. fix appendices (remove column breaks, reset row heights)
"""

import zipfile, shutil, subprocess, os
from lxml import etree
from docx import Document

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fix_docx(path):
    """Clear all element.text except w:t — removes invisible text duplication."""
    with zipfile.ZipFile(path, 'r') as z:
        files = {n: z.read(n) for n in z.namelist()}
    root = etree.fromstring(files['word/document.xml'])
    for elem in root.iter():
        if elem.tag.split('}')[-1] != 't' and elem.text is not None:
            elem.text = None
    files['word/document.xml'] = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)
    shutil.move(tmp, path)

def get_text_from_t(elem):
    """Read paragraph text from w:t children only (skip element.text)."""
    result = []
    for r in elem.iterchildren(w('r')):
        for t_elem in r.iterchildren(w('t')):
            if t_elem.text:
                result.append(t_elem.text)
    return ''.join(result).strip()

def merge_paras(body, f1, f2):
    """Merge two paragraphs separated by empties into one clean sentence."""
    ps = list(body.iterchildren(w('p')))
    p1 = p2 = None; p1i = p2i = -1
    for i, p in enumerate(ps):
        txt = get_text_from_t(p)
        if f1 in txt and p1 is None: p1, p1i = p, i
        if f2 in txt and p2 is None: p2, p2i = p, i
    if p1 is None or p2 is None: return False
    if p1i > p2i: p1, p2, p1i, p2i = p2, p1, p2i, p1i
    t1, t2 = get_text_from_t(p1), get_text_from_t(p2)
    pPr = p1.find(w('pPr'))
    for child in list(p1): p1.remove(child)
    if pPr is not None: p1.append(pPr)
    r = etree.SubElement(p1, w('r'))
    t = etree.SubElement(r, w('t'))
    merged = (t1.rstrip(',;. ') + ', ' + t2[0].lower() + t2[1:]) if t2 else t1
    t.text = merged
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    for j in range(p1i + 1, p2i + 1):
        try: body.remove(ps[j]); except: pass
    return True

# === MAIN ===
template = os.path.join(SKILL_DIR, 'references/Договор_шаблон.docx')
appendix_template = os.path.join(SKILL_DIR, 'references/Приложения_шаблон.docx')

# 1. Fix template
fix_docx(template)
print('Template fixed')

# 2. Generate (calls final_gen.py)
gen_script = os.path.join(os.path.dirname(__file__), '../../final_gen.py')
subprocess.run(['/tmp/docxenv/bin/python', gen_script], capture_output=True)

# 3. Fix output
for fn in ['Договор_1006.docx', 'Приложения_1006.docx']:
    fix_docx(f'/opt/data/cache/documents/{fn}')

# 4. Merge + fixes
d = Document('/opt/data/cache/documents/Договор_1006.docx')
body = d.element.body
merge_paras(body, 'доставки на Объект и', 'осуществить доставку в согласованный')
merge_paras(body, 'точки подключения', 'обязуется оплатить аренду генератора')
# Reset table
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

# 5. Appendices fixes
d2 = Document('/opt/data/cache/documents/Приложения_1006.docx')
body2 = d2.element.body
for elem in list(body2.iter()):
    if elem.tag == w('br') and elem.get(w('type')) == 'column':
        p = elem.getparent()
        if p is not None: p.remove(elem)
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
d2.save('/opt/data/cache/documents/Приложения_1006.docx')

print('✅ Done')
