#!/tmp/docxenv/bin/python
"""Generate contract and appendices as SEPARATE files — clean python-docx API."""

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re

# ─── DATA ─────────────────────────────────────────────────────────────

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

TOTAL_SHOW = "400 000,00"
TOTAL_WORDS = "Четыреста тысяч"
TOTAL_SUM = 400000.00

# ─── 1. CONTRACT ─────────────────────────────────────────────────────

doc = Document('/opt/data/cache/documents/Договор с реквизитами  (2).docx')

def replace_in_paragraphs(doc, old, new):
    for p in doc.paragraphs:
        if old in p.text:
            for r in p.runs:
                if old in r.text:
                    r.text = r.text.replace(old, new)
                    return True
    return False

# Header
replace_in_paragraphs(doc, 'Договор подряда №', 'Договор подряда № 1006')
replace_in_paragraphs(doc, 'г. Санкт-Петербург\t_________.', 'г. Санкт-Петербург\t10.07.2026.')

# Заказчик description
for p in doc.paragraphs:
    if 'именуемый в дальнейшем «Заказчик»' in p.text:
        new = ('Общество с ограниченной ответственностью «Абсолют», в лице Генерального директора '
               'Мучичка Дениса Ивановича, действующего на основании Устава, именуемое в дальнейшем «Заказчик», '
               'с одной стороны, и ИП Никандров Леонид Александрович, именуемый в дальнейшем «Подрядчик», '
               'действующий на основании ОГРНИП 325470400007178, с другой стороны, '
               'совместно именуемые «Стороны», заключили настоящий Договор о нижеследующем:')
        for r in p.runs:
            r.text = ''
        p.runs[0].text = new
        break

# Address
replace_in_paragraphs(doc, 'по адресу: _________________________________________',
                      'по адресу: Иннола Парк, Чемпионская улица (далее – Объект)')

# Phone in body
for p in doc.paragraphs:
    if '+798****7665' in p.text:
        for r in p.runs:
            if '+798****7665' in r.text:
                r.text = r.text.replace('+798****7665', '+7 981 722-76-65 (Илья)')

# Price paragraph
for p in doc.paragraphs:
    if 'Общая цена настоящего Договора составляет' in p.text:
        price_text = (f'Общая цена настоящего Договора составляет {TOTAL_SHOW} ₽ '
                      f'({TOTAL_WORDS} рублей), НДС не облагается в связи с применением '
                      f'Подрядчиком специального режима налогообложения. Цена настоящего Договора '
                      f'включает: стоимость работ Подрядчика по разработке эскизов и схем монтажа '
                      f'на Объекте, предоставляемых Подрядчиком материалов и оборудования, '
                      f'изготовлению, доставке и монтажу деревянных изделий и металлоконструкций, '
                      f'а также все предусмотренные действующим законодательством Российской Федерации '
                      f'налоги и сборы.')
        for r in p.runs:
            r.text = ''
        p.runs[0].text = price_text
        break

# Payment stages
for p in doc.paragraphs:
    txt = p.text.strip()
    
    if 'Аванс за проектирование в размере 20 000 руб' in txt:
        for r in p.runs:
            r.text = ''
        p.runs[0].text = ('Первый этап — предоплата на старт изготовления в размере 300 000 '
                         '(Триста тысяч) рублей. Заказчик оплачивает не позднее 2 (двух) '
                         'банковских дней с момента заключения настоящего Договора.')
    
    elif 'Аванс в размере 70%' in txt and 'утверждения проекта' in txt:
        for r in p.runs:
            r.text = ''
        p.runs[0].text = ('Второй этап — оплата по факту доставки в размере 80 000 '
                         '(Восемьдесят тысяч) рублей. Заказчик оплачивает не позднее 2 (двух) '
                         'банковских дней после доставки упакованных деталей на объект и '
                         'подписания Сторонами Акта приема-передачи деталей.')
    
    elif '20% от цены' in txt and 'доставки' in txt:
        for r in p.runs:
            r.text = ''
        p.runs[0].text = ('Третий этап — оплата по факту сдачи объекта в размере 20 000 '
                         '(Двадцать тысяч) рублей. Заказчик оплачивает после окончания работ '
                         'по монтажу и подписания Сторонами Акта выполненных работ.')
    
    elif '10% от цены' in txt and 'монтажа' in txt:
        for r in p.runs:
            r.text = ''

# Table: client details
table = doc.tables[0]
# R1: client name
table.rows[1].cells[0].paragraphs[0].clear()
table.rows[1].cells[0].paragraphs[0].add_run('ООО «Абсолют»').font.size = Pt(9)
# R2: INN/KPP
table.rows[2].cells[0].paragraphs[0].clear()
r = table.rows[2].cells[0].paragraphs[0].add_run('ИНН 7810597170 / КПП 780501001')
r.font.size = Pt(8)
# R4-R5: address
table.rows[4].cells[0].paragraphs[0].clear()
table.rows[4].cells[0].paragraphs[0].add_run('Юр. адрес: 196084, СПб,').font.size = Pt(7)
table.rows[5].cells[0].paragraphs[0].clear()
table.rows[5].cells[0].paragraphs[0].add_run('Московский пр., д. 109, корп. 3, лит. В').font.size = Pt(7)
# R8: OGRN
table.rows[8].cells[0].paragraphs[0].clear()
table.rows[8].cells[0].paragraphs[0].add_run('ОГРН 1107847252930').font.size = Pt(8)
# R9-R11: bank
table.rows[9].cells[0].paragraphs[0].clear()
table.rows[9].cells[0].paragraphs[0].add_run('р/с 40702810120090004156').font.size = Pt(8)
table.rows[10].cells[0].paragraphs[0].clear()
table.rows[10].cells[0].paragraphs[0].add_run('Северо-Западный филиал').font.size = Pt(8)
table.rows[11].cells[0].paragraphs[0].clear()
table.rows[11].cells[0].paragraphs[0].add_run('ЗАО "Банк Интеза" г. СПб').font.size = Pt(8)
# R13: phone (client)
table.rows[13].cells[0].paragraphs[0].clear()
table.rows[13].cells[0].paragraphs[0].add_run('Телефон: +7 911 235-05-08 (Али)').font.size = Pt(9)
table.rows[13].cells[1].paragraphs[0].clear()
# R13: phone (contractor)
for p in table.rows[13].cells[2].paragraphs:
    for r in p.runs:
        if '+798****7665' in r.text:
            r.text = r.text.replace('+798****7665', '+7 981 722-76-65 (Илья)')

doc.save('/opt/data/cache/documents/Договор_1006.docx')
print('✅ Договор_1006.docx')

# ─── 2. APPENDICES ──────────────────────────────────────────────────

doc2 = Document('/opt/data/cache/documents/ПриложенияШАБЛОН_1_2_3 (2).docx')

# Update headers
for p in doc2.paragraphs:
    if 'Приложение №1а' in p.text:
        for r in p.runs:
            r.text = r.text.replace('3.10.2024г.', '10.07.2026г.')
            if '________' in r.text:
                r.text = r.text.replace('________', '1006')
    if 'Приложение № 3 к договору' in p.text and '________' in p.text:
        for r in p.runs:
            r.text = r.text.replace('________', '1006')
            if '03.10.2024' in r.text:
                r.text = r.text.replace('03.10.2024', '10.07.2026')
    if 'Приложение № 2 к договору' in p.text:
        for r in p.runs:
            if '______' in r.text:
                r.text = r.text.replace('______', '1006')
            if '03.10.2024' in r.text:
                r.text = r.text.replace('03.10.2024', '10.07.2026')

# Fill spec table (table 0 + 1 = spec)
spec_tables = [doc2.tables[0], doc2.tables[1]]
all_rows = []
for t in spec_tables:
    all_rows.extend(t.rows)

# Fill first 26 data rows (skip header)
for idx, item in enumerate(ITEMS):
    ri = idx + 1  # skip header
    if ri >= len(all_rows):
        break
    num, name, qty, price, total = item
    row = all_rows[ri]
    cells_texts = [num, name, qty, price, total]
    for ci, ct in enumerate(cells_texts):
        if ci < len(row.cells):
            cell = row.cells[ci]
            cell.paragraphs[0].clear()
            r = cell.paragraphs[0].add_run(ct)
            r.font.size = Pt(8)

# Fill Итого
for p in doc2.paragraphs:
    if 'Итого на сумму:' in p.text:
        p.clear()
        r = p.add_run(f'Итого на сумму: {TOTAL_SHOW} ₽ ({TOTAL_WORDS} рублей 00 копеек)')
        r.font.size = Pt(11)
        r.bold = True
        break

# Fill сроки: Металлокаркас - 40 → 45
cell_srok = doc2.tables[2].rows[3].cells[2]
for pi, para in enumerate(cell_srok.paragraphs):
    for r in para.runs:
        if r.text == '40' and 'Металлокаркас' in cell_srok.text:
            r.text = '45'

doc2.save('/opt/data/cache/documents/Приложения_1006.docx')
print('✅ Приложения_1006.docx')

# ─── VERIFY ─────────────────────────────────────────────────────────
import os

for name in ['Договор_1006.docx', 'Приложения_1006.docx']:
    d = Document(f'/opt/data/cache/documents/{name}')
    sz = os.path.getsize(f'/opt/data/cache/documents/{name}')
    checks = []
    if name.startswith('Договор'):
        for p in d.paragraphs:
            if '1006' in p.text: checks.append('номер')
            if '10.07.2026' in p.text: checks.append('дата')
            if 'Иннола' in p.text: checks.append('адрес')
            if '300 000' in p.text: checks.append('300 000')
            if '80 000' in p.text: checks.append('80 000')
            if '20 000' in p.text: checks.append('20 000')
            if 'Мучичка' in p.text: checks.append('Мучичка')
        for t in d.tables:
            for row in t.rows:
                for c in row.cells:
                    if 'Али' in c.text: checks.append('Али')
                    if 'Илья' in c.text: checks.append('Илья')
        checks = list(set(checks))
    else:
        for p in d.paragraphs:
            if '1006' in p.text: checks.append('номер')
            if '10.07.2026' in p.text: checks.append('дата')
            if '400 000' in p.text: checks.append('400 000')
        for t in d.tables:
            for row in t.rows:
                for c in row.cells:
                    if '45' in c.text: checks.append('45 дней')
    
    print(f'  {name} ({sz:,}b): {len(d.paragraphs)}p, {len(d.tables)}t, fields={checks}')
