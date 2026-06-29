#!/usr/bin/env python3
"""Генератор письма-пояснения для клиента в формате DOCX"""

import sys
sys.path.insert(0, '/tmp/pdf_venv/lib/python3.13/site-packages')

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import os

doc = Document()

# Настройка полей страницы
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2)

# Стили
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)

# ===== ЗАГОЛОВОК =====
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Уважаемый клиент!')
run.bold = True
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

# ===== ВСТУПЛЕНИЕ =====
doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('В связи с корректировкой проекта лестницы были внесены изменения в спецификацию материалов и комплектующих (Приложение №1 к договору №2904). Ниже приведён подробный перечень изменений и перерасчёт стоимости.')
run.font.size = Pt(11)

# ===== РАЗДЕЛ 1 =====
p = doc.add_paragraph()
run = p.add_run('1. Увеличение толщины ступеней')
run.bold = True
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

p = doc.add_paragraph()
run = p.add_run('Было: ')
run.bold = True
p.add_run('Ступени и площадка — дуб сращенный, толщина 40 мм')
p = doc.add_paragraph()
run = p.add_run('Стало: ')
run.bold = True
p.add_run('Ступени и площадка — дуб сращенный, толщина 50 мм')
p = doc.add_paragraph('Увеличение толщины на 10 мм (+25%) привело к удорожанию материала на 34 320 руб. (расчёт на основании рыночных коэффициентов по Санкт-Петербургу).')

# ===== РАЗДЕЛ 2 =====
p = doc.add_paragraph()
run = p.add_run('2. Увеличение сечения балясин и столбов в ограждении')
run.bold = True
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

p = doc.add_paragraph()
run = p.add_run('Было:')
run.bold = True
doc.add_paragraph('• Балясины — сечение 40×40 мм', style='List Bullet')
doc.add_paragraph('• Столбы — сечение 80×80 мм', style='List Bullet')

p = doc.add_paragraph()
run = p.add_run('Стало:')
run.bold = True
doc.add_paragraph('• Балясины — сечение 50×50 мм', style='List Bullet')
doc.add_paragraph('• Столбы — сечение 100×100 мм', style='List Bullet')

p = doc.add_paragraph('Данные изменения затронули следующие позиции:')

# Таблица по ограждению
table = doc.add_table(rows=3, cols=4)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ['Позиция', 'Стоимость было', 'Стоимость стало', 'Удорожание']
for i, h in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = h
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(9)

data = [
    ['Ограждение (5,4 м.п.)', '87 768 руб.', '131 931 руб.', '+44 163 руб.'],
    ['Балюстрада (1,2 м.п.)', '21 720 руб.', '32 780 руб.', '+11 060 руб.'],
]
for r_idx, row_data in enumerate(data):
    for c_idx, val in enumerate(row_data):
        cell = table.rows[r_idx + 1].cells[c_idx]
        cell.text = val
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(9)

doc.add_paragraph()
p = doc.add_paragraph('Примечание: поручень дубовый остался без изменений. Удорожание связано только с увеличением сечения балясин и столбов (материал +56% по объёму).')

# ===== РАЗДЕЛ 3 =====
p = doc.add_paragraph()
run = p.add_run('3. Добавление балюстрады второго света')
run.bold = True
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

doc.add_paragraph('В проект добавлена новая позиция — балюстрада второго света протяжённостью 5,1 погонных метров, выполненная в той же конфигурации материалов:')
doc.add_paragraph('• Балясины — сечение 50×50 мм', style='List Bullet')
doc.add_paragraph('• Столбы — сечение 100×100 мм', style='List Bullet')
doc.add_paragraph('• Поручень — дуб сращенный', style='List Bullet')

p = doc.add_paragraph()
run = p.add_run('Стоимость дополнительной балюстрады: 139 317 руб.')
run.bold = True

# ===== РАЗДЕЛ 4 =====
p = doc.add_paragraph()
run = p.add_run('4. Перерасчёт скидки')
run.bold = True
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

doc.add_paragraph('Скидка 10% при оплате наличными пересчитана пропорционально от новой суммы всех позиций (поз. 1–10 + 7н):')
doc.add_paragraph('• Было: −43 850 руб.', style='List Bullet')
doc.add_paragraph('• Стало: −66 989 руб.', style='List Bullet')
doc.add_paragraph('• Увеличение скидки: −23 139 руб. (дополнительная выгода для клиента)', style='List Bullet')

# ===== ИТОГ =====
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('ИТОГОВЫЙ РАСЧЁТ')
run.bold = True
run.font.size = Pt(13)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

# Итоговая таблица
table2 = doc.add_table(rows=2, cols=2)
table2.style = 'Light Grid Accent 1'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER

# Заголовки
for i, h in enumerate(['Показатель', 'Сумма']):
    cell = table2.rows[0].cells[i]
    cell.text = h
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(10)

# Данные
for i, (label, val) in enumerate([
    ('Стоимость по исходной спецификации', '392 000 руб.'),
    ('Стоимость с учётом всех изменений', '597 721 руб.'),
]):
    cell0 = table2.rows[1].cells[0]
    cell1 = table2.rows[1].cells[1]
    if i == 0:
        cell0.text = label
        cell1.text = val
    else:
        # Добавляем строку
        row = table2.add_row()
        row.cells[0].text = label
        row.cells[1].text = val
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(10)

# Добавим строку с удорожанием
row = table2.add_row()
row.cells[0].text = 'Удорожание'
row.cells[1].text = '+205 721 руб. (+52,5%)'
for cell in row.cells:
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)

doc.add_paragraph()

# ===== СВОДНАЯ ТАБЛИЦА =====
p = doc.add_paragraph()
run = p.add_run('Сводная таблица изменений')
run.bold = True
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

table3 = doc.add_table(rows=6, cols=4)
table3.style = 'Light Grid Accent 1'
table3.alignment = WD_TABLE_ALIGNMENT.CENTER

headers3 = ['№', 'Позиция', 'Изменение', 'Удорожание']
for i, h in enumerate(headers3):
    cell = table3.rows[0].cells[i]
    cell.text = h
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(8)

data3 = [
    ['4', 'Ступени дуб сращенный', '40 мм → 50 мм', '+34 320 руб.'],
    ['5', 'Ограждение (5,4 м.п.)', 'Балясины 40→50 мм\nСтолбы 80→100 мм', '+44 163 руб.'],
    ['6', 'Балюстрада (1,2 м.п.)', 'Балясины 40→50 мм\nСтолбы 80→100 мм', '+11 060 руб.'],
    ['7н', 'Балюстрада второго света\n(5,1 м.п.)', 'Новая позиция', '+139 317 руб.'],
    ['11', 'Скидка 10%', 'Пересчитана от новой суммы', '−23 139 руб.*'],
]
for r_idx, row_data in enumerate(data3):
    for c_idx, val in enumerate(row_data):
        cell = table3.rows[r_idx + 1].cells[c_idx]
        cell.text = val
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(8)

doc.add_paragraph()
p = doc.add_paragraph('* Скидка увеличена пропорционально новой стоимости — дополнительная выгода для клиента.')
run = p.runs[0]
run.font.italic = True
run.font.size = Pt(9)

doc.add_paragraph()

# ===== ЗАКЛЮЧЕНИЕ =====
p = doc.add_paragraph()
run = p.add_run('Резюме:')
run.bold = True
run.font.size = Pt(11)

doc.add_paragraph('Общее удорожание проекта составило 205 721 руб. (+52,5% от исходной стоимости). Увеличение связано с тремя факторами:')
doc.add_paragraph('1) Усиление ступеней с 40 мм до 50 мм (повышение надёжности и долговечности);', style='List Number')
doc.add_paragraph('2) Увеличение сечения балясин (40→50 мм) и столбов (80→100 мм) в существующих ограждениях (улучшение внешнего вида и запаса прочности);', style='List Number')
doc.add_paragraph('3) Добавление балюстрады второго света протяжённостью 5,1 м.п.', style='List Number')

# Сохранение
output_path = '/opt/data/pismo_klientu.docx'
doc.save(output_path)
print(f'DOCX сохранён: {output_path}')
print(f'Размер файла: {os.path.getsize(output_path)} байт')
