#!/tmp/docxenv/bin/python
"""Final clean regenerate — both files from original templates, one pass each."""

from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ═══ DATA ═══════════════════════════════════════════════════════════

ITEMS = [
    ("1",  "Ступень 40мм до 1000мм / ЛИСТВЕННИЦА сращ.",         "18 шт",   "5 040 ₽",   "90 720 ₽"),
    ("2",  "Площадка (до 1200мм) 40мм / ЛИСТВЕННИЦА сращ.",       "2 м²",    "17 040 ₽",  "34 080 ₽"),
    ("3",  "Стоимость монтажа основных элементов",                  "—",       "—",         "26 400 ₽"),
    ("4",  "Подступенок / МДФ Эмаль",                              "19 шт",   "1 500 ₽",   "28 500 ₽"),
    ("5",  "Сапожок + добор / МДФ Эмаль (по кол-ву шагов)",        "20 шт",   "1 140 ₽",   "22 800 ₽"),
    ("6",  "Торец перекрытия (м.п.) / МДФ Эмаль",                  "1,9 м.п.","3 960 ₽",   "7 524 ₽"),
    ("7",  "Стоимость монтажа вспомогательных элементов",           "—",       "—",         "39 960 ₽"),
    ("8",  "Ограждение на марш / Поручень / Сосна / тип «П»",     "6,3 м.п.", "1 140 ₽",  "7 182 ₽"),
    ("9",  "Ограждение на марш / Столбы ограждения / Сосна",       "4 шт",    "2 160 ₽",   "8 640 ₽"),
    ("10", "Ограждение на марш / Балясины / Сосна / 1 на ступень", "17 шт",   "1 200 ₽",   "20 400 ₽"),
    ("11", "Стоимость монтажа отделки дерева (на марше)",           "—",       "—",         "15 096 ₽"),
    ("12", "Ограждение балкона / Поручень / Сосна / тип «П»",     "1 м.п.",  "1 140 ₽",   "1 140 ₽"),
    ("13", "Ограждение балкона / Столбы ограждения / Сосна",       "4 шт",    "2 160 ₽",   "8 640 ₽"),
    ("14", "Ограждение балкона / Балясины / Сосна",               "5 шт",    "1 200 ₽",   "6 000 ₽"),
    ("15", "Стоимость монтажа ограждений балкона",                 "—",       "—",         "3 920 ₽"),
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

def replace_text(doc, old, new):
    for p in doc.paragraphs:
        if old in p.text:
            for r in p.runs:
                if old in r.text:
                    r.text = r.text.replace(old, new)
                    return True
    return False

def clear_run_text(p, new_text):
    for r in p.runs:
        r.text = ''
    p.runs[0].text = new_text

def set_cell(cell, text, size=8):
    cell.paragraphs[0].clear()
    r = cell.paragraphs[0].add_run(str(text))
    r.font.size = Pt(size)
    return r

# ═══════════════════════════════════════════════════════════════════
# 1. CONTRACT
# ═══════════════════════════════════════════════════════════════════
doc = Document('/opt/data/cache/documents/doc_e268c972b68d_Договор с реквизитами  (2).docx')

replace_text(doc, 'Договор подряда №', 'Договор подряда № 1006')
replace_text(doc, 'г. Санкт-Петербург\t_________.', 'г. Санкт-Петербург\t10.07.2026.')

for p in doc.paragraphs:
    if 'именуемый в дальнейшем «Заказчик»' in p.text:
        clear_run_text(p, 'Общество с ограниченной ответственностью «Абсолют», в лице Генерального директора Мучичка Дениса Ивановича, действующего на основании Устава, именуемое в дальнейшем «Заказчик», с одной стороны, и ИП Никандров Леонид Александрович, именуемый в дальнейшем «Подрядчик», действующий на основании ОГРНИП 325470400007178, с другой стороны, совместно именуемые «Стороны», заключили настоящий Договор о нижеследующем:')
        break

replace_text(doc, 'по адресу: _________________________________________', 'по адресу: Иннола Парк, Чемпионская улица (далее – Объект)')

# Fix phone
for p in doc.paragraphs:
    if '+798****7665' in p.text:
        for r in p.runs:
            r.text = r.text.replace('+798****7665', '+7 981 722-76-65 (Илья)')

# Price
for p in doc.paragraphs:
    if 'Общая цена настоящего Договора составляет' in p.text:
        clear_run_text(p, 'Общая цена настоящего Договора составляет 400 000,00 ₽ (Четыреста тысяч рублей), НДС не облагается в связи с применением Подрядчиком специального режима налогообложения. Цена настоящего Договора включает: стоимость работ Подрядчика по разработке эскизов и схем монтажа на Объекте, предоставляемых Подрядчиком материалов и оборудования, изготовлению, доставке и монтажу деревянных изделий и металлоконструкций, а также все предусмотренные действующим законодательством Российской Федерации налоги и сборы.')
        break

# Payment stages
for p in doc.paragraphs:
    t = p.text.strip()
    if 'Аванс за проектирование в размере 20 000 руб' in t:
        clear_run_text(p, 'Первый этап — предоплата на старт изготовления в размере 300 000 (Триста тысяч) рублей. Заказчик оплачивает не позднее 2 (двух) банковских дней с момента заключения настоящего Договора.')
    elif 'Аванс в размере 70%' in t:
        clear_run_text(p, 'Второй этап — оплата по факту доставки в размере 80 000 (Восемьдесят тысяч) рублей. Заказчик оплачивает не позднее 2 (двух) банковских дней после доставки упакованных деталей на объект и подписания Сторонами Акта приема-передачи деталей.')
    elif '20% от цены' in t and 'доставки' in t:
        clear_run_text(p, 'Третий этап — оплата по факту сдачи объекта в размере 20 000 (Двадцать тысяч) рублей. Заказчик оплачивает после окончания работ по монтажу и подписания Сторонами Акта выполненных работ.')
    elif '10% от цены' in t and 'монтажа' in t:
        clear_run_text(p, '')

# Table: client requisites
t = doc.tables[0]
set_cell(t.rows[1].cells[0], 'ООО «Абсолют»', 9)
set_cell(t.rows[2].cells[0], 'ИНН 7810597170 / КПП 780501001', 8)
set_cell(t.rows[4].cells[0], 'Юр. адрес: 196084, СПб, Московский пр., д. 109, корп. 3, лит. В', 7)
set_cell(t.rows[8].cells[0], 'ОГРН 1107847252930', 8)
set_cell(t.rows[9].cells[0], 'р/с 40702810120090004156', 8)
set_cell(t.rows[10].cells[0], 'Северо-Западный филиал, ЗАО "Банк Интеза"', 7)
set_cell(t.rows[11].cells[0], 'г. Санкт-Петербург', 7)
set_cell(t.rows[13].cells[0], 'Телефон: +7 911 235-05-08 (Али)', 9)
t.rows[13].cells[1].paragraphs[0].clear()
# Fix contractor phone in table
for row in t.rows:
    for cell in row.cells:
        if '+798****7665' in cell.text:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.text = r.text.replace('+798****7665', '+7 981 722-76-65 (Илья)')

doc.save('/opt/data/cache/documents/Договор_1006.docx')
print('✅ Договор_1006.docx')

# ═══════════════════════════════════════════════════════════════════
# 2. APPENDICES
# ═══════════════════════════════════════════════════════════════════
doc2 = Document('/opt/data/cache/documents/doc_39ea89c978d1_ПриложенияШАБЛОН_1_2_3 (2).docx')

# Update headers
for p in doc2.paragraphs:
    t = p.text
    if 'Приложение №1а' in t:
        for r in p.runs:
            r.text = r.text.replace('3.10.2024г.', '10.07.2026г.')
            r.text = r.text.replace('________', '1006')
    if 'Приложение № 3 к договору' in t:
        for r in p.runs:
            r.text = r.text.replace('________', '1006')
            r.text = r.text.replace('03.10.2024', '10.07.2026')
    if 'Приложение № 2 к договору' in t:
        for r in p.runs:
            r.text = r.text.replace('______', '1006')
            r.text = r.text.replace('03.10.2024', '10.07.2026')

# Fill spec tables
all_spec_rows = list(doc2.tables[0].rows) + list(doc2.tables[1].rows)
for idx, item in enumerate(ITEMS):
    ri = idx + 1  # skip header
    if ri >= len(all_spec_rows):
        break
    row = all_spec_rows[ri]
    for ci, val in enumerate(item):
        if ci < len(row.cells):
            set_cell(row.cells[ci], val, 7)

# Remove empty rows from table 1
t1 = doc2.tables[1]
empty_rows = [row for row in t1.rows if not any(c.text.strip() for c in row.cells)]
for row in reversed(empty_rows):
    row._tr.getparent().remove(row._tr)

# Итого
for p in doc2.paragraphs:
    if 'Итого на сумму:' in p.text:
        p.clear()
        r = p.add_run('Итого на сумму: 400 000,00 ₽ (Четыреста тысяч рублей 00 копеек)')
        r.font.size = Pt(11)
        r.bold = True
        break

# 45 days fix
for t in doc2.tables:
    for row in t.rows:
        for cell in row.cells:
            if 'Металлокаркас' in cell.text:
                for p in cell.paragraphs:
                    for r in p.runs:
                        if r.text == '40' and 'Металлокаркас' in cell.text:
                            r.text = '45'

# Remove consecutive empty paragraphs (keep max 1)
body2 = doc2.element.body
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)
ps = list(body2.iterchildren(w('p')))
to_remove = []
i = 0
while i < len(ps):
    texts = list(ps[i].itertext())
    if not any(t.strip() for t in texts):
        run_end = i + 1
        while run_end < len(ps) and not any(t.strip() for t in ps[run_end].itertext()):
            run_end += 1
        run_len = run_end - i
        if run_len >= 2:
            for j in range(i + 1, run_end):
                to_remove.append(ps[j])
        i = run_end
    else:
        i += 1

for p in to_remove:
    try:
        body2.remove(p)
    except:
        pass

# Reduce font
for p in doc2.paragraphs:
    for r in p.runs:
        if r.font.size is None or r.font.size > Pt(9):
            r.font.size = Pt(9)

# Tight spacing
for p_elem in body2.iterchildren(w('p')):
    pPr = p_elem.find(w('pPr'))
    if pPr is None:
        pPr = etree.SubElement(p_elem, w('pPr'))
    spacing = pPr.find(w('spacing'))
    if spacing is None:
        spacing = etree.SubElement(pPr, w('spacing'))
    spacing.set(w('before'), '30')
    spacing.set(w('after'), '30')
    spacing.set(w('line'), '240')

doc2.save('/opt/data/cache/documents/Приложения_1006.docx')
print('✅ Приложения_1006.docx')

# ═══ VERIFY ═══════════════════════════════════════════════════════
import os
for name in ['Договор_1006.docx', 'Приложения_1006.docx']:
    d = Document('/opt/data/cache/documents/' + name)
    sz = os.path.getsize('/opt/data/cache/documents/' + name)
    empty = sum(1 for p in d.paragraphs if not p.text.strip())
    print(f'  {name}: {len(d.paragraphs)}p, {len(d.tables)}t, empty={empty}, {sz:,}b')
    
    # Key check
    for p in d.paragraphs:
        if 'Договор подряда № 1006' in p.text: print('    ✅ Номер 1006')
        if '10.07.2026' in p.text: print('    ✅ Дата')
        if 'Иннола Парк' in p.text: print('    ✅ Адрес')
        if 'Мучичка' in p.text: print('    ✅ Мучичка')
        if '300 000' in p.text: print('    ✅ 300 000')
        if '80 000' in p.text: print('    ✅ 80 000')
        if '20 000' in p.text: print('    ✅ 20 000')
        if '400 000,00' in p.text or '400 000,00' in p.text: print('    ✅ 400 000')
        if 'Приложение №1а к договору № 1006' in p.text: print('    ✅ Приложение №1а')

# Check appendices table 1 is full
d2 = Document('/opt/data/cache/documents/Приложения_1006.docx')
filled = sum(1 for row in d2.tables[1].rows if row.cells[1].text.strip())
if filled == len(d2.tables[1].rows):
    print(f'    ✅ Spec table 1: {filled}/{len(d2.tables[1].rows)} filled')
