#!/usr/bin/env python3
"""Генератор Дополнительного соглашения к договору (лестницы).
Заполни DATA dict → запусти `uv run python3 make_dopsogl.py [data.json]` → .docx

Гибкая нумерация:
- Обычные строки → 1), 2), ...
- Пустые строки → визуальный разделитель
- Строки с префиксом '—' или 'Итого' → без номера, жирным
"""

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import json, sys

DATA = {
    "contract_no": "_________",
    "contract_date": "_________",
    "sign_date": "___ _________",
    "contractor": {
        "full_name": "Бочаров Илья Андреевич",
        "short_name": "Бочаров И.А.",
        "birth": "02.08.1996",
        "passport": "4016 659028",
        "passport_issued": "11.01.2017 ТП 139 отдел УФМС РФ по СПб и ЛО Центрального р-на",
        "phone": "8.981.722-76-65",
    },
    "client": {
        "full_name": "_____________________________________",
        "short_name": "_________________________",
        "birth": "_______________",
        "passport": "_____________________________",
        "passport_issued": "__________________________________________________________________________",
        "phone": "___________________________",
    },
    "subject": "Описание предмета соглашения",
    "items": [
        "Услуга 1",
        "Услуга 2",
        "",
        "Итого по разделу: 50 000 руб.",
        "",
        "— Заголовок секции —",
        "Услуга 3",
    ],
    "total": 100000,
    "total_text": "сто тысяч",
    "payments": [("50 000", "пятьдесят тысяч рублей 00 коп")],
    "payment_labels": ["Оплата"],
    "output": None,
}


def add_para(doc, text, bold=False, size=11, align=None, space_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = "Calibri"
    run.bold = bold
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p


def build(data):
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2)

    c = data["contractor"]
    cl = data["client"]

    # ── Заголовок ──
    add_para(doc, "Дополнительное соглашение", bold=True, size=14,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc,
        f'К договору № {data["contract_no"]} от {data["contract_date"]} г.',
        size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc,
        f'Дата подписания: «{data["sign_date"]}» г.',
        size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    # ── Стороны ──
    add_para(doc, "Стороны:", bold=True, size=11, space_after=8)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("Исполнитель: ")
    run.font.size = Pt(11); run.font.name = "Calibri"; run.bold = True
    text = (f'{c["full_name"]}, {c["birth"]} г., '
            f'паспорт {c["passport"]}, выдан {c["passport_issued"]}, '
            f'тел. {c["phone"]}')
    run = p.add_run(text)
    run.font.size = Pt(10); run.font.name = "Calibri"

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run("Заказчик: ")
    run.font.size = Pt(11); run.font.name = "Calibri"; run.bold = True
    parts = [f'{cl["full_name"]}, {cl["birth"]} г.',
             f'паспорт {cl["passport"]}', f'выдан {cl["passport_issued"]}']
    if cl.get("phone"):
        parts.append(f'тел. {cl["phone"]}')
    run = p.add_run(", ".join(parts))
    run.font.size = Pt(10); run.font.name = "Calibri"

    # ── Предмет ──
    add_para(doc, f'{data["subject"]}:', bold=True, size=12, space_after=8)

    # ── Список услуг (гибкая нумерация) ──
    num = 0
    for item in data["items"]:
        if not item.strip():
            add_para(doc, "", size=4, space_after=2)
            continue
        if item.startswith("—") or item.startswith("Итого"):
            add_para(doc, item, bold=True, size=10, space_after=2)
        else:
            num += 1
            add_para(doc, f'{num}) {item}', size=10, space_after=2)

    add_para(doc, "", size=6, space_after=4)

    # ── Итого ──
    total_text = data.get("total_text") or f"{data['total']:,}".replace(",", " ")
    add_para(doc,
        f'Итого с учетом скидки: {data["total"]:,} руб. ({total_text} рублей)'.replace(",", " "),
        bold=True, size=11, space_after=12)

    # ── Оплата ──
    labels = data.get("payment_labels", ["Предоплата"])
    for i, (amount, amount_text) in enumerate(data["payments"]):
        label = labels[i] if i < len(labels) else f"Этап {i+1}"
        add_para(doc, f'{label}: {amount} руб. ({amount_text})', size=10, space_after=4)

    add_para(doc, "", size=6, space_after=16)

    # ── Подписи ──
    table = doc.add_table(rows=2, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    cell = table.cell(0, 0)
    p = cell.paragraphs[0]
    run = p.add_run("Заказчик:")
    run.font.size = Pt(11); run.font.name = "Calibri"; run.bold = True

    cell = table.cell(1, 0)
    p = cell.paragraphs[0]
    sig_lines = ["", "", "", "_____________", '/ ' + cl["short_name"] + ' /']
    for line in sig_lines:
        run = p.add_run(line + "\n")
        run.font.size = Pt(10); run.font.name = "Calibri"

    cell = table.cell(0, 1)
    p = cell.paragraphs[0]
    run = p.add_run("Исполнитель:")
    run.font.size = Pt(11); run.font.name = "Calibri"; run.bold = True

    cell = table.cell(1, 1)
    p = cell.paragraphs[0]
    sig_lines2 = ["", "", "", "_____________", '/ ' + c["short_name"] + ' /']
    for line in sig_lines2:
        run = p.add_run(line + "\n")
        run.font.size = Pt(10); run.font.name = "Calibri"

    out = data.get("output")
    if not out:
        client_slug = cl["full_name"].split()[-1].lower() if cl["full_name"] != "_____________________________________" else "client"
        out = f'Dopsogl_{client_slug}_{data["contract_no"]}.docx'
    doc.save(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            DATA.update(json.load(f))
    path = build(DATA)
    print(f"✅ {path}")
