#!/usr/bin/env python3
"""Письмо-пояснение для клиента в PDF (чистовой вариант)"""

import sys, os
sys.path.insert(0, '/tmp/pdf_venv/lib/python3.13/site-packages')

from fpdf import FPDF

FONT_DIR = '/usr/share/fonts/truetype/dejavu'

class PDF(FPDF):
    def __init__(self):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.add_font('DejaVu', '', os.path.join(FONT_DIR, 'DejaVuSans.ttf'))
        self.add_font('DejaVu', 'B', os.path.join(FONT_DIR, 'DejaVuSans-Bold.ttf'))
        self.add_font('DejaVuMono', '', os.path.join(FONT_DIR, 'DejaVuSansMono.ttf'))
        self.add_font('DejaVuMono', 'B', os.path.join(FONT_DIR, 'DejaVuSansMono-Bold.ttf'))

    def header(self):
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', '', 7)
        self.cell(0, 10, f'— {self.page_no()} —', align='C')


def build_pdf():
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    lm = 20
    pdf.set_left_margin(lm)
    pdf.set_x(lm)

    def bold(text, size=11, color=None):
        pdf.set_font('DejaVu', 'B', size)
        if color:
            pdf.set_text_color(*color)
        else:
            pdf.set_text_color(0x1F, 0x3A, 0x5F)
        pdf.cell(0, 6, text, align='L')
        pdf.ln(7)

    def normal(text, size=10):
        pdf.set_font('DejaVu', '', size)
        pdf.set_text_color(0, 0, 0)
        pdf.multi_cell(0, 5, text, align='L')
        pdf.ln(1)

    def bullet(text, size=10):
        pdf.set_font('DejaVu', '', size)
        pdf.set_text_color(0, 0, 0)
        pdf.set_x(lm + 5)
        pdf.cell(3, 5, '•', align='L')
        pdf.multi_cell(0, 5, text, align='L')
        pdf.set_x(lm)

    def numbered(num, text, size=10):
        pdf.set_font('DejaVu', '', size)
        pdf.set_text_color(0, 0, 0)
        pdf.set_x(lm + 5)
        pdf.multi_cell(0, 5, f'{num}) {text}', align='L')
        pdf.set_x(lm)

    def section(title):
        pdf.ln(2)
        bold(title, 12)
        pdf.ln(1)

    # ===== ЗАГОЛОВОК =====
    pdf.ln(5)
    bold('Уважаемый клиент!', 14, (0x1F, 0x3A, 0x5F))
    pdf.ln(3)

    normal('В связи с корректировкой проекта лестницы были внесены изменения в спецификацию материалов и комплектующих (Приложение №1 к договору №2904). Ниже приведён подробный перечень изменений и перерасчёт стоимости.')

    # ===== 1 =====
    section('1. Увеличение толщины ступеней')

    bold('Было:', 10, (0, 0, 0))
    normal('Ступени и площадка — дуб сращенный, толщина 40 мм')
    bold('Стало:', 10, (0, 0, 0))
    normal('Ступени и площадка — дуб сращенный, толщина 50 мм')
    normal('Увеличение толщины на 10 мм (+25%) привело к удорожанию материала на 34 320 руб. (расчёт на основании рыночных коэффициентов по Санкт-Петербургу).')

    # ===== 2 =====
    section('2. Увеличение сечения балясин и столбов в ограждении')

    bold('Было:', 10, (0, 0, 0))
    bullet('Балясины — сечение 40×40 мм')
    bullet('Столбы — сечение 80×80 мм')

    bold('Стало:', 10, (0, 0, 0))
    bullet('Балясины — сечение 50×50 мм')
    bullet('Столбы — сечение 100×100 мм')

    normal('Данные изменения затронули следующие позиции:')

    # Таблица
    col_w = [55, 28, 28, 28]
    headers = ['Позиция', 'Было', 'Стало', 'Удорожание']
    
    pdf.set_font('DejaVu', 'B', 8)
    pdf.set_fill_color(210, 210, 210)
    for h, w in zip(headers, col_w):
        pdf.cell(w, 7, h, border=1, fill=True, align='C')
    pdf.ln()

    data = [
        ('Ограждение (5,4 м.п.)', '87 768 руб.', '131 931 руб.', '+44 163 руб.'),
        ('Балюстрада (1,2 м.п.)', '21 720 руб.', '32 780 руб.', '+11 060 руб.'),
    ]
    pdf.set_font('DejaVu', '', 8)
    for row_data in data:
        for w, val in zip(col_w, row_data):
            pdf.cell(w, 6, val, border=1, align='C')
        pdf.ln()
    pdf.ln(2)

    normal('Примечание: поручень дубовый остался без изменений. Удорожание связано только с увеличением сечения балясин и столбов (объём материала +56%).')

    # ===== 3 =====
    section('3. Добавление балюстрады второго света')

    normal('В проект добавлена новая позиция — балюстрада второго света протяжённостью 5,1 погонных метров, выполненная в той же конфигурации материалов:')
    bullet('Балясины — сечение 50×50 мм')
    bullet('Столбы — сечение 100×100 мм')
    bullet('Поручень — дуб сращенный')

    pdf.set_font('DejaVu', 'B', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, 'Стоимость дополнительной балюстрады: 139 317 руб.', align='L')
    pdf.ln(7)

    # ===== 4 =====
    section('4. Перерасчёт скидки')

    normal('Скидка 10% при оплате наличными пересчитана пропорционально от новой суммы всех позиций (поз. 1–10 + 7н):')
    bullet('Было: −43 850 руб.')
    bullet('Стало: −66 989 руб.')
    bullet('Увеличение скидки: −23 139 руб. (дополнительная выгода для клиента)')

    # ===== ИТОГ =====
    pdf.ln(3)
    bold('ИТОГОВЫЙ РАСЧЁТ', 13)
    pdf.ln(1)

    col_w2 = [80, 50]
    pdf.set_font('DejaVu', 'B', 9)
    pdf.set_fill_color(210, 210, 210)
    for h, w in zip(['Показатель', 'Сумма'], col_w2):
        pdf.cell(w, 7, h, border=1, fill=True, align='C')
    pdf.ln()

    pdf.set_font('DejaVu', '', 9)
    pdf.cell(col_w2[0], 6, 'Стоимость по исходной спецификации', border=1, align='L')
    pdf.cell(col_w2[1], 6, '392 000 руб.', border=1, align='C')
    pdf.ln()
    pdf.cell(col_w2[0], 6, 'Стоимость с учётом всех изменений', border=1, align='L')
    pdf.cell(col_w2[1], 6, '597 721 руб.', border=1, align='C')
    pdf.ln()

    pdf.set_font('DejaVu', 'B', 9)
    pdf.set_text_color(0xCC, 0, 0)
    pdf.cell(col_w2[0], 7, 'Удорожание', border=1, align='L')
    pdf.cell(col_w2[1], 7, '+205 721 руб. (+52,5%)', border=1, align='C')
    pdf.ln(8)

    # ===== СВОДНАЯ ТАБЛИЦА =====
    pdf.set_text_color(0x1F, 0x3A, 0x5F)
    bold('Сводная таблица изменений', 12)

    col_w3 = [10, 55, 45, 30]
    headers3 = ['№', 'Позиция', 'Изменение', 'Удорожание']
    pdf.set_font('DejaVu', 'B', 7)
    pdf.set_fill_color(210, 210, 210)
    pdf.set_text_color(0, 0, 0)
    for h, w in zip(headers3, col_w3):
        pdf.cell(w, 7, h, border=1, fill=True, align='C')
    pdf.ln()

    data3 = [
        ('4', 'Ступени дуб сращенный', '40 мм → 50 мм', '+34 320 руб.'),
        ('5', 'Ограждение (5,4 м.п.)', 'Балясины 40→50 мм\nСтолбы 80→100 мм', '+44 163 руб.'),
        ('6', 'Балюстрада (1,2 м.п.)', 'Балясины 40→50 мм\nСтолбы 80→100 мм', '+11 060 руб.'),
        ('7н', 'Балюстрада второго\nсвета (5,1 м.п.)', 'Новая позиция', '+139 317 руб.'),
        ('11', 'Скидка 10%', 'Пересчитана от\nновой суммы', '−23 139 руб.*'),
    ]
    pdf.set_font('DejaVu', '', 7)
    for row_data in data3:
        h = 6 if '\n' not in row_data[2] else 9
        for w, val in zip(col_w3, row_data):
            if '\n' in val:
                pdf.cell(w, h, '', border=1, align='C')
            else:
                pdf.cell(w, h, val, border=1, align='C')
        pdf.ln()
    pdf.ln(1)

    pdf.set_font('DejaVu', '', 8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 4, '* Скидка увеличена пропорционально новой стоимости — дополнительная выгода для клиента.', align='L')
    pdf.ln(6)

    # ===== РЕЗЮМЕ =====
    pdf.set_text_color(0x1F, 0x3A, 0x5F)
    bold('Резюме:', 11, (0, 0, 0))
    normal('Общее удорожание проекта составило 205 721 руб. (+52,5% от исходной стоимости). Увеличение связано с тремя факторами:')
    numbered(1, 'Усиление ступеней с 40 мм до 50 мм (повышение надёжности и долговечности);')
    numbered(2, 'Увеличение сечения балясин (40→50 мм) и столбов (80→100 мм) в существующих ограждениях (улучшение внешнего вида и запаса прочности);')
    numbered(3, 'Добавление балюстрады второго света протяжённостью 5,1 м.п.')

    output_path = '/opt/data/pismo_klientu.pdf'
    pdf.output(output_path)
    print(f'PDF сохранён: {output_path}')
    print(f'Размер файла: {os.path.getsize(output_path)} байт')

if __name__ == '__main__':
    build_pdf()
