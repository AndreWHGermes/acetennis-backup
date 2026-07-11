#!/tmp/docxenv/bin/python
"""Clean both files: fill missing items, remove blanks, compress layout."""

from docx import Document
from docx.shared import Pt
from lxml import etree
from copy import deepcopy

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda tag: '{%s}%s' % (W, tag)

ITEMS_16_26 = [
    ("16", "Расходные материалы для каркаса / тип БЕТОН",     "1 этаж",  "20 800 ₽", "20 800 ₽"),
    ("17", "Обработка: грунт + тонировка + лак-эмаль",        "—",       "—",        "38 000 ₽"),
    ("18", "Подсветка / тип: на датчик / свет: тёплый",      "20 шт",   "4 200 ₽",  "84 000 ₽"),
    ("19", "Трансформатор 12В + подключение",                 "1 шт",    "10 000 ₽", "10 000 ₽"),
    ("20", "Блок управления подсветкой + 2 датчика",          "1 шт",    "20 000 ₽", "20 000 ₽"),
    ("21", "Доставка, упаковка, погрузка/разгрузка",          "1 шт",    "7 000 ₽",  "7 000 ₽"),
    ("22", "Стоимость замера (подарок)",                      "—",       "0 ₽",      "0 ₽"),
    ("23", "Скидка индивидуально –19%",                       "—",       "—",        "−93 921 ₽"),
    ("24", "Скидка округление цены",                          "—",       "—",        "−401 ₽"),
    ("25", "*** (доп. бонус)",                                "—",       "—",        "0 ₽"),
    ("26", "*** (доп. бонус)",                                "—",       "—",        "0 ₽"),
]

def fill_cell(cell, text, size=7):
    cell.paragraphs[0].clear()
    return cell.paragraphs[0].add_run(str(text))

def add_table_row(table, values):
    """Add a row by cloning the last row's structure."""
    last_tr = table.rows[-1]._tr
    new_tr = deepcopy(last_tr)
    table._tbl.append(new_tr)
    # Clear text and fill
    new_row = table.rows[-1]
    for ci, val in enumerate(values):
        if ci < len(new_row.cells):
            cell = new_row.cells[ci]
            for p in cell.paragraphs:
                p.clear()
                p.add_run(str(val)).font.size = Pt(7)

def count_empty_paras_elements(body):
    """Count consecutive empty paragraphs."""
    ps = list(body.iterchildren(w('p')))
    empty_runs = []
    consec = 0
    for p in ps:
        texts = list(p.itertext())
        if not any(t.strip() for t in texts):
            consec += 1
        else:
            if consec > 3:
                empty_runs.append((consec, ps.index(p) - consec, p))
            consec = 0
    return empty_runs

# ═══════════════════════════════════════════════
# 1. APPENDICES
# ═══════════════════════════════════════════════
doc = Document('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')
body = doc.element.body

# Fill table 1 with items 16-26
t1 = doc.tables[1]
existing = len(t1.rows)
for ri, item in enumerate(ITEMS_16_26):
    if ri < existing:
        row = t1.rows[ri]
        for ci, val in enumerate(item):
            if ci < len(row.cells):
                row.cells[ci].paragraphs[0].clear()
                row.cells[ci].paragraphs[0].add_run(str(val)).font.size = Pt(7)
    else:
        add_table_row(t1, item)

print('Appendices: table 1 has %d rows (filled %d items)' % (len(t1.rows), len(ITEMS_16_26)))

# Remove empty rows from all tables
for ti in range(len(doc.tables)):
    t = doc.tables[ti]
    to_remove = []
    for ri, row in enumerate(t.rows):
        all_empty = True
        for cell in row.cells:
            if cell.text.strip():
                all_empty = False
                break
        if all_empty:
            to_remove.append(row)
    for row in reversed(to_remove):
        row._tr.getparent().remove(row._tr)
    if to_remove:
        print('  Table %d: removed %d empty rows' % (ti, len(to_remove)))

# Remove runs of 4+ empty paragraphs, keep 1 max
ps = list(body.iterchildren(w('p')))
to_remove_p = []
i = 0
while i < len(ps):
    texts = list(ps[i].itertext())
    if not any(t.strip() for t in texts):
        run_start = i
        run_end = i
        while run_end < len(ps) and not any(t.strip() for t in ps[run_end].itertext()):
            run_end += 1
        run_len = run_end - run_start
        if run_len >= 4:
            for j in range(run_start + 1, run_end):
                to_remove_p.append(ps[j])
        i = run_end
    else:
        i += 1

for p in set(to_remove_p):
    try:
        body.remove(p)
    except:
        pass
print('  Removed %d empty paragraphs' % len(to_remove_p))

# Reduce font in all paras and tables
for p in doc.paragraphs:
    for r in p.runs:
        if r.font.size is None or r.font.size > Pt(9):
            r.font.size = Pt(9)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    if r.font.size is None or r.font.size > Pt(7.5):
                        r.font.size = Pt(7.5)

# Tight spacing
for p_elem in body.iterchildren(w('p')):
    pPr = p_elem.find(w('pPr'))
    if pPr is None:
        pPr = etree.SubElement(p_elem, w('pPr'))
    spacing = pPr.find(w('spacing'))
    if spacing is None:
        spacing = etree.SubElement(pPr, w('spacing'))
    spacing.set(w('before'), '20')
    spacing.set(w('after'), '20')
    spacing.set(w('line'), '240')

doc.save('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')
print('✅ Appendices cleaned')

# ═══════════════════════════════════════════════
# 2. CONTRACT
# ═══════════════════════════════════════════════
doc2 = Document('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')
body2 = doc2.element.body

# Remove runs of 3+ empty paras, keep 1 max
ps2 = list(body2.iterchildren(w('p')))
to_remove_p2 = []
i = 0
while i < len(ps2):
    texts = list(ps2[i].itertext())
    if not any(t.strip() for t in texts):
        run_start = i
        run_end = i
        while run_end < len(ps2) and not any(t.strip() for t in ps2[run_end].itertext()):
            run_end += 1
        run_len = run_end - run_start
        if run_len >= 3:
            for j in range(run_start + 1, run_end):
                to_remove_p2.append(ps2[j])
        i = run_end
    else:
        i += 1

for p in set(to_remove_p2):
    try:
        body2.remove(p)
    except:
        pass
print('Contract: removed %d empty paragraphs' % len(to_remove_p2))

# Adjust spacing
for p_elem in body2.iterchildren(w('p')):
    texts = list(p_elem.itertext())
    text = ' '.join(t.strip() for t in texts if t.strip())
    pPr = p_elem.find(w('pPr'))
    if pPr is None:
        pPr = etree.SubElement(p_elem, w('pPr'))
    spacing = pPr.find(w('spacing'))
    if spacing is None:
        spacing = etree.SubElement(pPr, w('spacing'))
    
    if not text.strip():
        spacing.set(w('before'), '0')
        spacing.set(w('after'), '0')
        spacing.set(w('line'), '200')
    elif any(h in text for h in ['Предмет Договора', 'Обязательства Сторон',
            'Порядок сдачи-приёмки', 'Цена Договора', 'Качество и гарантии',
            'Ответственность Сторон', 'Срок действия Договора', 'Разрешение споров',
            'Заключительные положения', 'Приложения', 'Реквизиты и подписи',
            'Подрядчик обязуется:', 'Заказчик обязуется:']):
        spacing.set(w('before'), '120')
        spacing.set(w('after'), '40')
        spacing.set(w('line'), '260')
    else:
        spacing.set(w('before'), '20')
        spacing.set(w('after'), '20')
        spacing.set(w('line'), '250')

doc2.save('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')
print('✅ Contract cleaned')

# ─── VERIFY ─────────────────────────────────────────────────────────
import os
for name in ['Договор_Абсолют_заполненный.docx', 'Приложения_Абсолют_заполненные.docx']:
    path = '/opt/data/cache/documents/' + name
    d = Document(path)
    empty_p = sum(1 for p in d.paragraphs if not p.text.strip())
    sz = os.path.getsize(path)
    print(f'\n{name}: {len(d.paragraphs)}p, {len(d.tables)}t, {empty_p} empty, {sz:,}b')
    
    if 'Приложения' in name:
        t1 = d.tables[1]
        filled = sum(1 for row in t1.rows if row.cells[1].text.strip())
        print(f'  Spec table 1 filled: {filled}/{len(t1.rows)}')
    else:
        for p in d.paragraphs:
            if 'Иннола' in p.text:
                print(f'  Address: ✓')
                break
