#!/tmp/docxenv/bin/python
"""Generate the contract + appendices for OOO Absolut → IP Nikandrov."""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from copy import deepcopy
import re

# ─── DATA ─────────────────────────────────────────────────────────────

ITEMS = [
    ("1",  "Ступень 40мм до 1000мм / ЛИСТВЕННИЦА сращ.",      "18 шт",   "5 040 ₽",   "90 720 ₽"),
    ("2",  "Площадка (до 1200мм) 40мм / ЛИСТВЕННИЦА сращ.",     "2 м²",    "17 040 ₽",  "34 080 ₽"),
    ("3",  "Стоимость монтажа основных элементов",                "—",       "—",         "26 400 ₽"),
    ("4",  "Подступенок / МДФ Эмаль",                            "19 шт",   "1 500 ₽",   "28 500 ₽"),
    ("5",  "Сапожок + добор / МДФ Эмаль (по кол-ву шагов)",      "20 шт",   "1 140 ₽",   "22 800 ₽"),
    ("6",  "Торец перекрытия (м.п.) / МДФ Эмаль",                "1,9 м.п.","3 960 ₽",   "7 524 ₽"),
    ("7",  "Стоимость монтажа вспомогательных элементов",         "—",       "—",         "39 960 ₽"),
    ("8",  "Ограждение на марш / Поручень / Сосна / тип «П»",   "6,3 м.п.", "1 140 ₽",   "7 182 ₽"),
    ("9",  "Ограждение на марш / Столбы ограждения / Сосна",      "4 шт",    "2 160 ₽",   "8 640 ₽"),
    ("10", "Ограждение на марш / Балясины / Сосна / 1 на ступень","17 шт",  "1 200 ₽",   "20 400 ₽"),
    ("11", "Стоимость монтажа отделки дерева (на марше)",         "—",       "—",         "15 096 ₽"),
    ("12", "Ограждение балкона / Поручень / Сосна / тип «П»",    "1 м.п.",  "1 140 ₽",   "1 140 ₽"),
    ("13", "Ограждение балкона / Столбы ограждения / Сосна",      "1 шт",    "2 160 ₽",   "2 160 ₽"),
    ("14", "Ограждение балкона / Балясины / Сосна",              "5 шт",    "1 200 ₽",   "6 000 ₽"),
    ("15", "Стоимость монтажа ограждений балкона",                "—",       "—",         "3 920 ₽"),
    ("16", "Расходные материалы для каркаса / тип БЕТОН",         "1 этаж",  "20 800 ₽",  "20 800 ₽"),
    ("17", "Обработка: грунт + тонировка + лак-эмаль",           "—",       "—",         "38 000 ₽"),
    ("18", "Подсветка / тип: на датчик / свет: тёплый",          "20 шт",   "4 200 ₽",   "84 000 ₽"),
    ("19", "Трансформатор 12В + подключение",                     "1 шт",    "10 000 ₽",  "10 000 ₽"),
    ("20", "Блок управления подсветкой + 2 датчика",              "1 шт",    "20 000 ₽",  "20 000 ₽"),
    ("21", "Доставка, упаковка, погрузка/разгрузка",              "1 шт",    "7 000 ₽",   "7 000 ₽"),
    ("22", "Стоимость замера (подарок)",                          "—",       "0 ₽",       "0 ₽"),
    ("23", "Скидка индивидуально –19%",                           "—",       "—",         "−93 921 ₽"),
    ("24", "Скидка округление цены",                              "—",       "—",         "−401 ₽"),
    ("25", "*** (доп. бонус)",                                    "—",       "—",         "0 ₽"),
    ("26", "*** (доп. бонус)",                                    "—",       "—",         "0 ₽"),
]

TOTAL_DISCOUNTED = "400 000,00"
TOTAL_WORDS = "Четыреста тысяч"
TOTAL_NO_DISCOUNT = "494 322,00"
TOTAL_DISCOUNT = "94 322,00"

CONTRACT_DATE = "07.07.2026"
CONTRACT_NUM = "________"

# ─── HELPER ──────────────────────────────────────────────────────────

def set_cell(cell, text, bold=False, size=9, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    return p

def set_cells(row, texts, bold=False, size=8, align=WD_ALIGN_PARAGRAPH.LEFT):
    for i, t in enumerate(texts):
        if i < len(row.cells):
            set_cell(row.cells[i], t, bold=bold, size=size, align=align)

def find_replace_paragraph(doc, marker, replacement, bold=False):
    """Find paragraph containing marker and replace its text."""
    for p in doc.paragraphs:
        if marker in p.text:
            for run in p.runs:
                if marker in run.text:
                    run.text = run.text.replace(marker, replacement)
                    run.bold = bold
                    return
            # If marker split across runs
            full = p.text
            if marker in full:
                # Clear all runs and set new text
                for run in p.runs:
                    run.text = ""
                p.runs[0].text = full.replace(marker, replacement)
                p.runs[0].bold = bold
            return

# ─── 1. CONTRACT ──────────────────────────────────────────────────────

doc = Document('/opt/data/cache/documents/doc_e268c972b68d_Договор с реквизитами  (2).docx')

# Contract number & date
find_replace_paragraph(doc, "Договор подряда №", f"Договор подряда № {CONTRACT_NUM}")
find_replace_paragraph(doc, "г. Санкт-Петербург\t_________.", f"г. Санкт-Петербург\t{CONTRACT_DATE}.")

# Заказчик block – replace the whole paragraph
for p in doc.paragraphs:
    if "именуемый в дальнейшем «Заказчик»" in p.text:
        full = p.text
        # Replace the Заказчик description
        new = ("Общество с ограниченной ответственностью «Абсолют», в лице Генерального директора "
               "Мучичка Дениса Ивановича, действующего на основании Устава, именуемое в дальнейшем «Заказчик», "
               "с одной стороны, и ИП Никандров Леонид Александрович, именуемый в дальнейшем «Подрядчик», "
               "действующий на основании ОГРНИП 325470400007178, с другой стороны, "
               "совместно именуемые «Стороны», заключили настоящий Договор о нижеследующем:")
        # Clear and set
        for run in p.runs:
            run.text = ""
        p.runs[0].text = new
        break

# Address of object – replace placeholder
find_replace_paragraph(doc, "по адресу: _________________________________________",
                       "по адресу: _________________________________________")

# Contacts in п.2.1.6 – replace phone/email
find_replace_paragraph(doc, "+798****7665", "+7 981 722-76-65")
find_replace_paragraph(doc, "loftbocharov@yandex.ru", "loftbocharov@yandex.ru")

# Price in п.4.1
for p in doc.paragraphs:
    if "Общая цена настоящего Договора составляет" in p.text:
        for r in p.runs:
            if "__________________" in r.text:
                r.text = r.text.replace("__________________", TOTAL_DISCOUNTED)
            if "(" in r.text and ")" in r.text and "рублей" in r.text:
                # Try to fill in the words
                if "__________________" in r.text:
                    r.text = r.text.replace(
                        "__________________",
                        TOTAL_WORDS
                    )
        break

# Find the payments section (п.4.2)
payments = [
    "20 000 руб.",  # аванс за проектирование
    "70%",
    "20%",
    "10%",
]
for p in doc.paragraphs:
    # Аванс за проектирование
    if "Аванс за проектирование в размере 20 000 руб." in p.text:
        for r in p.runs:
            if "20 000 руб" in r.text:
                pass  # keep 20k
    # 70% аванс
    if "Аванс в размере 70%" in p.text and "утверждения проекта" in p.text:
        total = float(TOTAL_DISCOUNTED.replace(" ", "").replace(",", "."))
        advance70 = total * 0.7
        for r in p.runs:
            if "70%" in r.text:
                r.text = f"Аванс в размере 70% {advance70:,.2f}₽ ".replace(",", " ") + \
                         f"({TOTAL_WORDS} ) рублей. Заказчик оплачивает не позднее 2(двух) банковских дней с момента утверждения проекта."
                break
    # 20% после доставки
    if "20% от цены" in p.text and "доставки" in p.text:
        total = float(TOTAL_DISCOUNTED.replace(" ", "").replace(",", "."))
        part20 = total * 0.2
        for r in p.runs:
            if "20%" in r.text:
                r.text = f"Часть цены настоящего Договора в размере 20% от цены настоящего Договора, "\
                         f"составляющую {part20:,.2f}₽ ".replace(",", " ") + \
                         f"({TOTAL_WORDS} ) рублей, Заказчик оплачивает не позднее 2 (двух) банковских дней "\
                         f"после доставки упакованных деревянных деталей на объект и подписания Сторонами Акта приема-передачи деталей."
                break
    # 10% после монтажа
    if "10% от цены" in p.text and "монтажа" in p.text:
        total = float(TOTAL_DISCOUNTED.replace(" ", "").replace(",", "."))
        part10 = total * 0.1
        for r in p.runs:
            if "10%" in r.text:
                r.text = f"Оставшуюся часть цены настоящего Договора в размере 10% от цены настоящего Договора, "\
                         f"составляющую {part10:,.2f}₽ ".replace(",", " ") + \
                         f"({TOTAL_WORDS} ) рублей, Заказчик оплачивает после окончания работ по монтажу "\
                         f"и подписания Сторонами Акта выполненных работ."
                break

# Fill table – client details
for ti, table in enumerate(doc.tables):
    if ti == 0:
        # R0: Заказчик / Подрядчик
        # R1: Ф.И.О.
        set_cell(table.rows[1].cells[0], "ООО «Абсолют»", bold=True, size=9)
        # R3: Паспортные данные / ИНН
        # Actually this table has client data columns
        for ri, row in enumerate(table.rows):
            cells_text = [c.text.strip() for c in row.cells]
            label = cells_text[0] if cells_text else ""
            if "Ф.И.О." in label:
                set_cell(row.cells[1], "Мучичка Денис Иванович", size=9)
            elif "Паспортные данные" in label:
                # Leave passport, fill ИНН
                pass  # ИНН already there for подрядчик
            elif "Телефон" in label:
                set_cell(row.cells[1], "+7 911 235-05-08 (Али)", size=9)
            elif "Адрес электронной почты" in label:
                set_cell(row.cells[1], "—", size=9)
            elif "Расчётный счёт" in label or "К/с" in label or "БИК" in label:
                pass  # Keep подрядчик bank details

# Add client bank details – need to add a row or insert
# The table has rows with bank details for подрядчик.
# Let me add rows for заказчик bank details
# Actually let me find and fill the right cells more carefully
for ti, table in enumerate(doc.tables):
    if ti == 0:
        # Add bank details for Заказчик in the first column
        # Find "Расчётный счёт" row
        for ri, row in enumerate(table.rows):
            cells_text = [c.text.strip()[:20] for c in row.cells]
            label = (row.cells[0].text.strip() if len(row.cells) > 0 else "")
            val = (row.cells[1].text.strip() if len(row.cells) > 1 else "")
            if "Расчётный счёт" in val and len(row.cells) > 0 and not row.cells[0].text.strip():
                # This is the подрядчик bank row - add client bank in col 0
                set_cell(row.cells[0], "р/с 40702810120090004156", size=8)
            elif "К/с" in val and len(row.cells) > 0:
                if not row.cells[0].text.strip():
                    set_cell(row.cells[0], "в Северо-Западном Филиале", size=8)
            elif "БИК" in val and len(row.cells) > 0:
                if not row.cells[0].text.strip():
                    set_cell(row.cells[0], 'ЗАО "Банк Интеза" г. СПб', size=8)

doc.save('/opt/data/cache/documents/Договор_Абсолют_заполненный.docx')
print("✅ Договор сохранён")

# ─── 2. APPENDIX 1 — SPECIFICATION ────────────────────────────────────

doc2 = Document('/opt/data/cache/documents/doc_39ea89c978d1_ПриложенияШАБЛОН_1_2_3 (2).docx')

# Update Приложение №1а header
for p in doc2.paragraphs:
    if "Приложение №1а" in p.text:
        for r in p.runs:
            r.text = r.text.replace("3.10.2024г.", f"{CONTRACT_DATE}г.")
            if "________" in r.text:
                r.text = r.text.replace("________", CONTRACT_NUM)
        break

# Find the specification table (first table)
spec_table = doc2.tables[0]

# Fill rows 1-22 with items
for idx, item in enumerate(ITEMS):
    ri = idx + 1  # row index (skip header)
    if ri >= len(spec_table.rows):
        break
    num, name, qty, price, total = item
    set_cells(spec_table.rows[ri], [num, name, qty, price, total], size=8)

# Find "Итого на сумму:" paragraph and fill
for p in doc2.paragraphs:
    if "Итого на сумму:" in p.text:
        for r in p.runs:
            if "_________" in r.text:
                r.text = r.text.replace(
                    "_________ ₽ (_______________тысяч рублей 00 копеек)",
                    f"{TOTAL_DISCOUNTED} ₽ ({TOTAL_WORDS} рублей 00 копеек)"
                )
        break

# Also update Приложение №3 header
for p in doc2.paragraphs:
    if "Приложение № 3" in p.text and "договору" in p.text:
        for r in p.runs:
            if "________" in r.text:
                r.text = r.text.replace("________", CONTRACT_NUM)
        break

# Update Приложение №2 header
for p in doc2.paragraphs:
    if "Приложение № 2" in p.text and "договору" in p.text:
        for r in p.runs:
            if "______" in r.text:
                r.text = r.text.replace("______", CONTRACT_NUM)
        break

doc2.save('/opt/data/cache/documents/Приложения_Абсолют_заполненные.docx')
print("✅ Приложения сохранены")

# ─── 3. REPORT ────────────────────────────────────────────────────────

print()
print("=== СВОДКА ===")
print(f"Договор № {CONTRACT_NUM} от {CONTRACT_DATE}")
print(f"Заказчик: ООО «Абсолют» (Мучичка Денис Иванович)")
print(f"Подрядчик: ИП Никандров Леонид Александрович")
print(f"Контакт Заказчика: Али, +7 911 235-05-08")
print(f"Контакт Подрядчика: Илья, +7 981 722-76-65")
print(f"Сумма: {TOTAL_DISCOUNTED} ₽ ({TOTAL_WORDS} рублей)")
print(f"Кол-во позиций в спецификации: {len(ITEMS)}")
