#!/tmp/docxenv/bin/python
"""Fix remaining issues: 'тысяч тысяч' → 'тысяч', 10% payment, table phone."""

from docx import Document
from docx.shared import Pt

doc_path = '/opt/data/cache/documents/Договор_Абсолют_заполненный.docx'
doc = Document(doc_path)

TOTAL = 400_000.00
TOTAL_WORDS = "Четыреста тысяч"
part10 = TOTAL * 0.1

# Fix 1: "Четыреста тысяч тысяч" → "Четыреста тысяч"
for p in doc.paragraphs:
    if "Четыреста тысяч тысяч" in p.text:
        for r in p.runs:
            if "Четыреста тысяч тысяч" in r.text:
                r.text = r.text.replace("Четыреста тысяч тысяч", "Четыреста тысяч")
            elif "тысяч тысяч" in r.text:
                r.text = r.text.replace("тысяч тысяч", "тысяч")

# Fix 2: P71 - 10% payment
for p in doc.paragraphs:
    if "Оставшуюся часть цены настоящего Договора в размере 10%" in p.text:
        for r in p.runs:
            r.text = ""
        amt_str = f"{part10:,.2f}".replace(",", " ")
        p.runs[0].text = (
            f"Оставшуюся часть цены настоящего Договора в размере 10% — {amt_str} ₽ "
            f"({TOTAL_WORDS} рублей). Заказчик оплачивает после окончания работ по монтажу "
            f"и подписания Сторонами Акта выполненных работ."
        )
        p.runs[0].bold = False
        break

# Fix 3: Подрядчик телефон in table (R13)
for ti, table in enumerate(doc.tables):
    if ti == 0:
        for ri, row in enumerate(table.rows):
            for ci, cell in enumerate(row.cells):
                if "+798****7665" in cell.text:
                    for p in cell.paragraphs:
                        for r in p.runs:
                            r.text = r.text.replace("+798****7665", "+7 981 722-76-65 (Илья)")

# Fix 4: Подрядчик phone in body text – replace in all paragraphs
for p in doc.paragraphs:
    if "+798****7665" in p.text:
        for r in p.runs:
            r.text = r.text.replace("+798****7665", "+7 981 722-76-65 (Илья)")

doc.save(doc_path)
print("✅ Финальные исправления применены")

# Verify
doc2 = Document(doc_path)
for p in doc2.paragraphs:
    txt = p.text.strip()
    if any(kw in txt for kw in ['Общая цена', '70% —', '20% —', '10% —', 'Четыреста тысяч тысяч', '+7 981', '+798****']):
        print(f"  {txt[:130]}")

for ti, table in enumerate(doc2.tables):
    if ti == 0:
        for ri in [13, 14]:
            cells = [c.text.strip()[:50] for c in table.rows[ri].cells]
            print(f"  R{ri}: {' | '.join(cells)}")
