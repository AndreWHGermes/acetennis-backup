#!/tmp/docxenv/bin/python
"""Clean both files: fill missing items, remove blanks, compress layout."""

from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

ITEMS_16_26 = [
    ("16", "Расходные материалы для каркаса / тип БЕТОН",          "1 этаж",  "20 800 ₽",  "20 800 ₽"),
    ("17", "Обработка: грунт + тонировка + лак-эмаль",             "—",       "—",         "38 000 ₽"),
    ("18", "Подсветка / тип: на датчик / свет: тёплый",           "20 шт",   "4 200 ₽",   "84 000 ₽"),
    ("19", "Трансформатор 12В + подключение",                      "1 шт",    "10 000 ₽",  "10 000 ₽"),
    ("20", "Блок управления подсветкой + 2 датчика",               "1 шт",    "20 000 ₽",  "20 000 ₽"),
    ("21", "Доставка, упаковка, погрузка/разгрузка",               "1 шт",    "7 000 ₽",   "7 000 ₽"),
    ("22", "Стоимость замера (подарок)",                            "—",       "0 ₽",       "0 ₽"),
    ("23", "Скидка индивидуально –19%",                            "—",       "—",         "−93 921 ₽"),
    ("24", "Скидка округление цены",                                "—",       "—",         "−401 ₽"),
    ("25", "*** (доп. бонус)",                                      "—",       "—",         "0 ₽"),
    ("26", "*** (доп. бонус)",                                      "—",       "—",         "0 ₽"),
]

def fill_cell(cell, text, size=7):
    cell.paragraphs[0].clear()
    r = cell.paragraphs[0].add_run(str(text))
    r.font.size = Pt(size)
    return r

def remove_empty_table_rows(table):
    """Remove rows where ALL cells are empty."""
    rows_to_remove = []
    for ri, row in enumerate(table.rows):
        all_empty = True
        for cell in row.cells:
            if cell.text.strip():
                all_empty = False
                break
        if all_empty:
            rows_to_remove.append(row)
    for row in reversed(rows_to_remove):
        tr = row._tr
        tr.getparent().remove(tr)
    return len(rows_to_remove)

def add_row_to_table(table, cells_texts, size=7):
    """Add a row to the table and fill cells."""
    # Copy last row XML structure
    last_row = table.rows[-1]
    new_tr = etree.SubElement(table._tbl, '{%s}\1' % W)
    # Copy each cell structure from last row
    for ci, cell_elem in enumerate(last_row._tr.findall('{%s}\1' % W)):
        new_tc = etree.SubElement(new_tr, '{%s}\1' % W)
        # Copy cell properties
        tcPr = cell_elem.find('{%s}\1' % W)
        if tcPr is not None:
            new_tcPr = etree.SubElement(new_tc, '{%s}\1' % W)
            for child in tcPr:
                new_tcPr.append(deepcopy(child))
        # Add paragraph with text
        new_p = etree.SubElement(new_tc, '{%s}\1' % W)
        if ci < len(cells_texts):
            new_r = etree.SubElement(new_p, '{%s}\1' % W)
            new_t = etree.SubElement(new_r, '{%s}\1' % W)
            new_t.text = str(cells_texts[ci])
            new_t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')

from copy import deepcopy

# ═══════════════════════════════════════════════════════════════════════
# 1. FIX APPENDICES
# ═══════════════════════════════════════════════════════════════════════
doc = Document('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')

# Table 1 = continuation of spec (items 16+)
table1 = doc.tables[1]

# First check how many rows exist vs needed
existing = len(table1.rows)
needed = len(ITEMS_16_26)  # 11 items
print(f'Table 1: {existing} existing rows, {needed} needed')

# Fill existing rows with items 16-...
for ri, item in enumerate(ITEMS_16_26):
    if ri < existing:
        row = table1.rows[ri]
        for ci, ct in enumerate(item):
            if ci < len(row.cells):
                fill_cell(row.cells[ci], ct, size=7)
    else:
        # Need to add row
        add_row_to_table(table1, item, size=7)

print(f'After: {len(table1.rows)} rows')

# Now remove any remaining empty rows from table 1
removed = remove_empty_table_rows(table1)
print(f'Removed {removed} empty rows from table 1')

# Also remove empty rows from other tables
for ti in [2, 3]:
    t = doc.tables[ti]
    r = remove_empty_table_rows(t)
    if r:
        print(f'Removed {r} empty rows from table {ti}')

# Clean empty paragraphs in appendices
body = doc.element.body
ps = list(body.iterchildren('{%s}\1' % W))
to_remove = []
consec = 0
for p in ps:
    texts = list(p.itertext())
    has_text = any(t.strip() for t in texts)
    if not has_text:
        consec += 1
    else:
        if consec > 3:  # keep max 3 consecutive empties
            # Remove all but last 1
            pass  # Will handle differently
        consec = 0

# Simpler: just remove runs of 4+ empty paras, keep 1 max
to_remove = []
for i in range(len(ps)):
    if not any(t.strip() for t in ps[i].itertext()):
        # Check if this is part of a run of 3+
        run_start = i
        run_len = 0
        while i + run_len < len(ps) and not any(t.strip() for t in ps[i + run_len].itertext()):
            run_len += 1
        if run_len >= 4:
            # Keep only 1 (the first one)
            for j in range(run_start + 1, run_start + run_len):
                to_remove.append(ps[j])
        i += run_len

for p in set(to_remove):
    try:
        body.remove(p)
    except:
        pass

# Reduce font in all paragraphs
for p in doc.paragraphs:
    for r in p.runs:
        if r.font.size is None or r.font.size > Pt(9):
            r.font.size = Pt(9)

# Reduce font in all table cells
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    if r.font.size is None or r.font.size > Pt(7.5):
                        r.font.size = Pt(7.5)

# Reduce paragraph spacing
for p_elem in body.iterchildren('{%s}\1' % W):
    pPr = p_elem.find('{%s}\1' % W)
    if pPr is None:
        pPr = etree.SubElement(p_elem, '{%s}\1' % W)
    spacing = pPr.find('{%s}\1' % W)
    if spacing is None:
        spacing = etree.SubElement(pPr, '{%s}\1' % W)
    spacing.set('{%s}\1' % W, '40')
    spacing.set('{%s}\1' % W, '40')
    spacing.set('{%s}\1' % W, '240')

doc.save('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')
print('✅ Appendices cleaned')

# ═══════════════════════════════════════════════════════════════════════
# 2. FIX CONTRACT
# ═══════════════════════════════════════════════════════════════════════
doc2 = Document('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')

# Clean empty paragraphs – reduce consecutive empties to max 1
body2 = doc2.element.body
ps2 = list(body2.iterchildren('{%s}\1' % W))
to_remove2 = []
i = 0
while i < len(ps2):
    texts = list(ps2[i].itertext())
    if not any(t.strip() for t in texts):
        run_start = i
        run_len = 0
        while i + run_len < len(ps2) and not any(t.strip() for t in ps2[i + run_len].itertext()):
            run_len += 1
        if run_len >= 3:
            # Keep 1, remove rest
            for j in range(run_start + 1, run_start + run_len):
                to_remove2.append(ps2[j])
        i += run_len if run_len > 0 else 1
    else:
        i += 1

for p in set(to_remove2):
    try:
        body2.remove(p)
    except:
        pass

# Adjust spacing
for p_elem in body2.iterchildren('{%s}\1' % W):
    texts = list(p_elem.itertext())
    text = ' '.join(t.strip() for t in texts if t.strip())
    pPr = p_elem.find('{%s}\1' % W)
    if pPr is None:
        pPr = etree.SubElement(p_elem, '{%s}\1' % W)
    spacing = pPr.find('{%s}\1' % W)
    if spacing is None:
        spacing = etree.SubElement(pPr, '{%s}\1' % W)
    
    if not text.strip():
        spacing.set('{%s}\1' % W, '0')
        spacing.set('{%s}\1' % W, '0')
        spacing.set('{%s}\1' % W, '200')
    elif any(h in text for h in ['Предмет Договора', 'Обязательства Сторон', 
            'Порядок сдачи-приёмки', 'Цена Договора', 'Качество и гарантии',
            'Ответственность Сторон', 'Срок действия Договора', 'Разрешение споров',
            'Заключительные положения', 'Приложения', 'Реквизиты и подписи',
            'Подрядчик обязуется:', 'Заказчик обязуется:']):
        spacing.set('{%s}\1' % W, '140')
        spacing.set('{%s}\1' % W, '40')
        spacing.set('{%s}\1' % W, '260')
    else:
        spacing.set('{%s}\1' % W, '20')
        spacing.set('{%s}\1' % W, '20')
        spacing.set('{%s}\1' % W, '250')

doc2.save('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')
print('✅ Contract cleaned')

# ─── VERIFY ─────────────────────────────────────────────────────────
for name in ['Договор_Абсолют_заполненный.docx', 'Приложения_Абсолют_заполненные.docx']:
    d = Document(f'/opt/data/cache/documents/{name}')
    empty = sum(1 for p in d.paragraphs if not p.text.strip())
    print(f'{name}: {len(d.paragraphs)}p, {len(d.tables)}t, {empty} empty paras')
    
    if 'Приложения' in name:
        # Check table 1 is filled
        t1 = d.tables[1]
        filled = 0
        for row in t1.rows:
            if row.cells[0].text.strip() and row.cells[1].text.strip():
                filled += 1
        print(f'  Table 1 filled rows: {filled}/{len(t1.rows)}')
        # Check all items present
        for t in d.tables:
            for row in t.rows:
                for c in row.cells:
                    if 'Металлокаркас - 45' in c.text:
                        print(f'  ✅ 45 days confirmed')
