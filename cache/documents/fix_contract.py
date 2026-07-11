#!/tmp/docxenv/bin/python
"""Fix the generated contract — clean up price fields, payments, contacts, client details."""

from docx import Document
from docx.shared import Pt

doc_path = '/opt/data/cache/documents/Договор_Абсолют_заполненный.docx'
doc = Document(doc_path)

TOTAL = 400_000.00
TOTAL_WORDS = "Четыреста тысяч"

def replace_in_paragraph(p, old, new, bold=False):
    """Replace text across all runs in a paragraph."""
    full = p.text
    if old not in full:
        return False
    # Replace text across all runs
    new_full = full.replace(old, new)
    # Clear all runs
    for r in p.runs:
        r.text = ""
    # Put all text in first run
    if p.runs:
        p.runs[0].text = new_full
        p.runs[0].bold = bold
    else:
        # No runs – add one
        run = p.add_run(new_full)
        run.bold = bold
    return True

# Fix 1: Общая цена (п.4.1)
for p in doc.paragraphs:
    if "Общая цена настоящего Договора составляет" in p.text:
        clean = f"Общая цена настоящего Договора составляет {TOTAL:,.2f} ₽ ({TOTAL_WORDS} тысяч) рублей, "\
                "НДС не облагается в связи с применением Подрядчиком специального режима налогообложения. "\
                "Цена настоящего Договора включает: стоимость работ Подрядчика по разработке эскизов "\
                "и схем монтажа на Объекте, предоставляемых Подрядчиком материалов и оборудования, "\
                "изготовлению, доставке и монтажу деревянных изделий и металлоконструкций, а также "\
                "все предусмотренные действующим законодательством Российской Федерации налоги и сборы."
        # Clear all runs
        for r in p.runs:
            r.text = ""
        p.runs[0].text = clean
        break

# Fix 2: Аванс за проектирование
for p in doc.paragraphs:
    if 'Аванс за проектирование в размере 20 000 руб.' in p.text:
        for r in p.runs:
            r.text = ""
        p.runs[0].text = "Аванс за проектирование в размере 20 000 руб. Заказчик оплачивает не позднее 2(двух) банковских дней с момента заключения настоящего Договора."
        break

# Fix 3: Аванс 70%
advance70 = TOTAL * 0.7
for p in doc.paragraphs:
    if '70%' in p.text and 'утверждения проекта' in p.text:
        for r in p.runs:
            r.text = ""
        amt_str = f"{advance70:,.2f}".replace(",", " ")
        p.runs[0].text = f"Аванс в размере 70% — {amt_str} ₽ ({TOTAL_WORDS} тысяч) рублей. Заказчик оплачивает не позднее 2(двух) банковских дней с момента утверждения проекта."
        break

# Fix 4: Аванс 20% после доставки
part20 = TOTAL * 0.2
for p in doc.paragraphs:
    if '20% от цены' in p.text and 'доставки' in p.text:
        for r in p.runs:
            r.text = ""
        amt_str = f"{part20:,.2f}".replace(",", " ")
        p.runs[0].text = f"Часть цены настоящего Договора в размере 20% — {amt_str} ₽ ({TOTAL_WORDS} тысяч) рублей. Заказчик оплачивает не позднее 2 (двух) банковских дней после доставки упакованных деревянных деталей на объект и подписания Сторонами Акта приема-передачи деталей."
        break

# Fix 5: Аванс 10% после монтажа
part10 = TOTAL * 0.1
for p in doc.paragraphs:
    if '10% от цены' in p.text and 'монтажа' in p.text:
        for r in p.runs:
            r.text = ""
        amt_str = f"{part10:,.2f}".replace(",", " ")
        p.runs[0].text = f"Оставшуюся часть цены настоящего Договора в размере 10% — {amt_str} ₽ ({TOTAL_WORDS} тысяч) рублей. Заказчик оплачивает после окончания работ по монтажу и подписания Сторонами Акта выполненных работ."
        break

# Fix 6: Подрядчик телефон – "+798****7665" → "+7 981 722-76-65 (Илья)"
for p in doc.paragraphs:
    if "+798****7665" in p.text:
        for r in p.runs:
            r.text = r.text.replace("+798****7665", "+7 981 722-76-65 (Илья)")

# Fix 7: Подрядчик телефон in таблице
for ti, table in enumerate(doc.tables):
    if ti == 0:
        for ri, row in enumerate(table.rows):
            for ci, cell in enumerate(row.cells):
                if "+798****7665" in cell.text:
                    for p in cell.paragraphs:
                        for r in p.runs:
                            r.text = r.text.replace("+798****7665", "+7 981 722-76-65 (Илья)")

# Fix 8: Add client bank details properly
# The table has rows for bank info in column 2 (подрядчик).
# We need to fill corresponding info in column 0 (заказчик)
bank_info = [
    "р/с 40702810120090004156",
    "в Северо-Западном Филиале",
    'ЗАО "Банк Интеза" г. СПб',
]
for ti, table in enumerate(doc.tables):
    if ti == 0:
        # Add rows for client bank if needed, or fill empty cells
        # R9 has "Расчётный счёт" in col1/2 for подрядчик
        # R9-R12: bank details for подрядчик. Fill col0 for заказчик
        table.rows[9].cells[0].paragraphs[0].clear()
        table.rows[9].cells[0].paragraphs[0].add_run(bank_info[0]).font.size = Pt(8)
        
        table.rows[10].cells[0].paragraphs[0].clear()
        table.rows[10].cells[0].paragraphs[0].add_run(bank_info[1]).font.size = Pt(8)
        
        # R11: К/c row - fill client side
        # Actually R11 already has client text, R12 has БИК
        # Insert at R11 or after
        # Let's check R11
        r11c0 = table.rows[11].cells[0].text.strip()
        if not r11c0:
            table.rows[11].cells[0].paragraphs[0].clear()
            table.rows[11].cells[0].paragraphs[0].add_run(bank_info[2]).font.size = Pt(8)

# Fix 9: Add client INN, OGRN, KPP
# Need to find где вставить ИНН/ОГРН заказчика в таблицу подписей
# The table has R3 "Паспортные данные:" in col0 and "ИНН 471702831853" in col1
# We should add ИНН/ОГРН/КПП заказчика
# Let's check the structure
for ti, table in enumerate(doc.tables):
    if ti == 0:
        # Add a row after R2 for client INN
        # Actually let's look at R2 - it's empty in col0 too
        table.rows[2].cells[0].paragraphs[0].clear()
        run = table.rows[2].cells[0].paragraphs[0].add_run("ИНН 7810597170 / КПП 780501001")
        run.font.size = Pt(8)
        
        # Row 8 has "Код подразделения" – use it for OGRN
        table.rows[8].cells[0].paragraphs[0].clear()
        run = table.rows[8].cells[0].paragraphs[0].add_run("ОГРН 1107847252930")
        run.font.size = Pt(8)
        
        # Add client address to R3 or nearby
        table.rows[4].cells[0].paragraphs[0].clear()
        run = table.rows[4].cells[0].paragraphs[0].add_run("Юр. адрес: 196084, СПб,")
        run.font.size = Pt(7)
        
        table.rows[5].cells[0].paragraphs[0].clear()
        run = table.rows[5].cells[0].paragraphs[0].add_run("Московский пр., д. 109, корп. 3, лит. В")
        run.font.size = Pt(7)

doc.save(doc_path)
print("✅ Договор исправлен")

# ─── VERIFY ───────────────────────────────────────────────────────────
doc2 = Document(doc_path)
print()
for p in doc2.paragraphs:
    txt = p.text.strip()
    if any(kw in txt for kw in ['Общая цена', 'Аванс за проектирование', '70%', '20% от цены', '10% от цены', '+7 981', '+798****']):
        print(f"  {txt[:150]}")

for ti, table in enumerate(doc2.tables):
    if ti == 0:
        for ri, row in enumerate(table.rows):
            cells = [c.text.strip()[:60] for c in row.cells]
            if any(c for c in cells if c):
                print(f"  R{ri}: {' | '.join(cells)}")
