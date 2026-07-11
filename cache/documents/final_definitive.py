#!/tmp/docxenv/bin/python
"""Fix ALL element-level text duplication in DOCX, then rebuild clean."""

import zipfile, shutil, subprocess, os
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def fix_docx(path):
    """Fix all doubled text by clearing element.text on non-t elements."""
    with zipfile.ZipFile(path, 'r') as z:
        files = {n: z.read(n) for n in z.namelist()}
    root = etree.fromstring(files['word/document.xml'])
    
    # Clear .text on every element that is NOT a w:t
    for elem in root.iter():
        tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
        if tag != 't' and elem.text is not None:
            elem.text = None
    
    files['word/document.xml'] = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)
    shutil.move(tmp, path)
    return True

# 1. Fix template
fix_docx('/opt/data/cache/documents/doc_e268c972b68d_Договор с реквизитами  (2).docx')
print('✅ Template fixed')

# 2. Copy to skill
shutil.copy2(
    '/opt/data/cache/documents/doc_e268c972b68d_Договор с реквизитами  (2).docx',
    '/opt/data/skills/business-automation/contract-generator/references/Договор_шаблон.docx'
)
print('✅ Skill template updated')

# 3. Generate fresh
subprocess.run(['/tmp/docxenv/bin/python', '/opt/data/cache/documents/final_gen.py'], capture_output=True)
print('✅ Fresh files generated')

# 4. Fix output files
for fn in ['Договор_1006.docx', 'Приложения_1006.docx']:
    fix_docx(f'/opt/data/cache/documents/{fn}')
print('✅ Output files fixed')

# 5. Apply merge + table fixes
from docx import Document
from lxml import etree as lxml_etree

d = Document('/opt/data/cache/documents/Договор_1006.docx')
body = d.element.body
W2 = W
w2 = lambda t: '{%s}%s' % (W2, t)

def merge_paras(body, f1, f2):
    ps = list(body.iterchildren(w2('p')))
    p1 = p2 = None
    p1i = p2i = -1
    for i, p in enumerate(ps):
        txt = ''.join(p.itertext())
        if f1 in txt and p1 is None: p1, p1i = p, i
        if f2 in txt and p2 is None: p2, p2i = p, i
    if p1 is None or p2 is None: return False
    if p1i > p2i: p1, p2, p1i, p2i = p2, p1, p2i, p1i
    # Get text from the t child elements directly (skip element.text)
    def get_text_from_t_only(elem):
        result = []
        for r in elem.iterchildren(w2('r')):
            for t_elem in r.iterchildren(w2('t')):
                if t_elem.text:
                    result.append(t_elem.text)
        return ''.join(result).strip()
    
    t1 = get_text_from_t_only(p1)
    t2 = get_text_from_t_only(p2)
    pPr = p1.find(w2('pPr'))
    
    # Clear all children
    for child in list(p1):
        p1.remove(child)
    
    if pPr is not None:
        p1.append(pPr)
    r = lxml_etree.SubElement(p1, w2('r'))
    t = lxml_etree.SubElement(r, w2('t'))
    merged_text = t1.rstrip(',;. ') + ', ' + t2[0].lower() + t2[1:] if t2 else t1
    t.text = merged_text
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    for j in range(p1i + 1, p2i + 1):
        try:
            body.remove(ps[j])
        except:
            pass
    return True

merge_paras(body, 'доставки на Объект и', 'осуществить доставку в согласованный')
merge_paras(body, 'точки подключения к источнику электроэнергии', 'обязуется оплатить аренду генератора')

# Table fixes
t = d.tables[0]
for row in t.rows:
    trPr = row._tr.find(w2('trPr'))
    if trPr is not None:
        th = trPr.find(w2('trHeight'))
        if th is not None: th.set(w2('val'), '0'); th.set(w2('rule'), 'atLeast')
tblPr = t._tbl.find(w2('tblPr'))
if tblPr is not None:
    tw = tblPr.find(w2('tblW'))
    if tw is not None: tw.set(w2('w'), '9638'); tw.set(w2('type'), 'dxa')

d.save('/opt/data/cache/documents/Договор_1006.docx')

# Appendices fixes
d2 = Document('/opt/data/cache/documents/Приложения_1006.docx')
body2 = d2.element.body
for elem in list(body2.iter()):
    if elem.tag == w2('br') and elem.get(w2('type')) == 'column':
        p = elem.getparent()
        if p is not None: p.remove(elem)
for t2 in d2.tables:
    for row in t2.rows:
        trPr = row._tr.find(w2('trPr'))
        if trPr is not None:
            th = trPr.find(w2('trHeight'))
            if th is not None: th.set(w2('val'), '0'); th.set(w2('rule'), 'atLeast')
    tblPr = t2._tbl.find(w2('tblPr'))
    if tblPr is not None:
        tw = tblPr.find(w2('tblW'))
        if tw is not None: tw.set(w2('w'), '9500'); tw.set(w2('type'), 'dxa')
d2.save('/opt/data/cache/documents/Приложения_1006.docx')

# Verify
for name in ['Договор_1006.docx', 'Приложения_1006.docx']:
    d = Document(f'/opt/data/cache/documents/{name}')
    ok = True
    for p in d.paragraphs:
        if 'доставки на Объект' in p.text:
            c = p.text.count('осуществить доставку')
            if c != 1:
                print(f'❌ {name}: merge count={c}')
                ok = False
            else:
                print(f'✅ {name}: merge OK')
        
        # Check for real duplicates
        if any(g in p.text for g in ['позднеепозднее', 'днейдней', 'рабочихрабочих']):
            print(f'❌ {name}: DOUBLED WORDS in: {p.text[:40]}...')
            ok = False
    
    empty = sum(1 for p in d.paragraphs if not p.text.strip())
    body = d.element.body
    cols = len([e for e in body.iter() if e.tag == w2('br') and e.get(w2('type')) == 'column'])
    print(f'  {len(d.paragraphs)}p, {empty}e, {cols}colbr, {"✅" if ok else "❌"}')
