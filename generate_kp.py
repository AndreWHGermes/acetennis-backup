#!/usr/bin/env python3
"""Генератор КП (Приложение №1) с пересчитанными значениями в PDF"""

import sys
import os
sys.path.insert(0, '/tmp/pdf_venv/lib/python3.13/site-packages')

from fpdf import FPDF

FONT_DIR = '/usr/share/fonts/truetype/dejavu'

class PDF(FPDF):
    def __init__(self):
        super().__init__(orientation='P', unit='mm', format='A4')
        # Добавляем Unicode-шрифты с кириллицей
        self.add_font('DejaVu', '', os.path.join(FONT_DIR, 'DejaVuSans.ttf'), uni=True)
        self.add_font('DejaVu', 'B', os.path.join(FONT_DIR, 'DejaVuSans-Bold.ttf'), uni=True)
        self.add_font('DejaVuMono', '', os.path.join(FONT_DIR, 'DejaVuSansMono.ttf'), uni=True)
        self.add_font('DejaVuMono', 'B', os.path.join(FONT_DIR, 'DejaVuSansMono-Bold.ttf'), uni=True)

    def header(self):
        self.set_font('DejaVu', 'B', 10)
        self.cell(0, 5, 'Приложение N 1', align='L')
        self.ln(4)
        self.set_font('DejaVu', '', 8)
        self.cell(0, 4, 'К договору N _2904_ от "__" ___________ 2026 г.', align='L')
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', '', 7)
        self.cell(0, 10, f'Страница {self.page_no()}/{{nb}}', align='C')


def build_pdf():
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Данные для таблицы: (№, название, кол-во, ед, цена_было, цена_стало, сумма_было, сумма_стало, changed)
    rows = [
        ("1", "Проектирование", "1", "шт", "1", "1", "1", "1", False),
        ("2", "Каркас лестницы / Сосна АБ цельная", "1", "шт", "96 600", "96 600", "96 600", "96 600", False),
        ("3", "Подступенок / Сосна АБ", "21", "шт", "960", "960", "20 160", "20 160", False),
        ("4", "Ступени, Площадка / Дуб сращенный (40 -> 50 мм)", "20", "шт", "6 864", "8 580", "137 280", "171 600", True),
        ("5", "Ограждение / сосна. Поручень / Дуб (балясины 40->50, столбы 80->100 мм)", "5,4", "м.п.", "16 253", "24 432", "87 768", "131 931", True),
        ("6", "Балюстрада / сосна. Поручень / Дуб (балясины 40->50, столбы 80->100 мм)", "1,2", "м.п.", "18 100", "27 317", "21 720", "32 780", True),
        ("7", "Окраска (масло тон воск / эмаль RAL)", "1", "шт", "38 000", "38 000", "38 000", "38 000", False),
        ("8", "Монтаж", "1", "шт", "20 000", "20 000", "20 000", "20 000", False),
        ("9", "Доставка (КП Алые Парусы)", "100", "км", "100", "100", "10 000", "10 000", False),
        ("10", "Фрезеровка ступени для подсветки", "19", "шт", "500", "500", "9 500", "9 500", False),
        ("", "", "", "", "", "", "", "", False),
        ("7н", "Балюстрада второго света / сосна. Поручень / Дуб (балясины 50, столбы 100 мм)", "5,1", "м.п.", "—", "27 317", "—", "139 317", True),
        ("", "", "", "", "", "", "", "", False),
        ("11", "Скидка 10% при оплате наличными\n(пересчитана от новой суммы поз. 1-10+7н)", "1", "шт", "-10%", "-10%", "-43 850", "-66 989", True),
        ("12", "Компенсация стоимости замера", "1", "шт", "-2 000", "-2 000", "-2 000", "-2 000", False),
        ("13", "Индивидуальная скидка (округление цены)", "1", "шт", "-3 179", "-3 179", "-3 179", "-3 179", False),
    ]

    # Заголовок
    pdf.set_font('DejaVu', 'B', 11)
    pdf.cell(0, 7, 'СПЕЦИФИКАЦИЯ МАТЕРИАЛОВ И КОМПЛЕКТУЮЩИХ', align='C')
    pdf.ln(7)
    pdf.set_font('DejaVu', '', 7.5)
    pdf.cell(0, 4, '(перерасчёт на увеличенные толщины — строки с изменениями выделены)', align='C')
    pdf.ln(6)

    # Ширины колонок
    col_w = [7, 68, 10, 9, 19, 19, 22, 22]
    headers = ['N', 'Элемент конструкции / материал', 'Кол-во', 'Ед.', 'Цена ед.\nбыло', 'Цена ед.\nстало', 'Сумма\nбыло', 'Сумма\nстало']
    
    table_w = sum(col_w)
    left_margin = (210 - table_w) / 2
    pdf.set_left_margin(left_margin)
    pdf.set_x(left_margin)

    # Заголовки таблицы
    pdf.set_font('DejaVu', 'B', 6.5)
    pdf.set_fill_color(210, 210, 210)
    for hdr, w in zip(headers, col_w):
        pdf.cell(w, 10, hdr, border=1, fill=True, align='C')
    pdf.ln()

    # Строки таблицы
    old_total = 0
    new_total = 0
    
    for row in rows:
        num, name, qty, unit, old_price, new_price, old_sum_str, new_sum_str, changed = row
        
        if not num:
            pdf.ln(2)
            continue
        
        old_sum = int(old_sum_str.replace(' ', '')) if old_sum_str.replace(' ', '').lstrip('-').isdigit() else 0
        new_sum = int(new_sum_str.replace(' ', '')) if new_sum_str.replace(' ', '').lstrip('-').isdigit() else 0
        old_total += old_sum
        new_total += new_sum
        
        h = 7
        
        # Заливка
        if changed:
            pdf.set_fill_color(255, 255, 180)
            fill = True
        else:
            pdf.set_fill_color(255, 255, 255)
            fill = False
        
        pdf.set_text_color(0, 0, 0)
        pdf.set_font('DejaVu', 'B' if changed else '', 7)
        pdf.set_x(left_margin)
        
        # Проверка разрыва
        if pdf.get_y() + h > 265:
            pdf.add_page()
            pdf.set_font('DejaVu', 'B', 6.5)
            pdf.set_fill_color(210, 210, 210)
            pdf.set_x(left_margin)
            for hdr, w in zip(headers, col_w):
                pdf.cell(w, 10, hdr, border=1, fill=True, align='C')
            pdf.ln()
            pdf.set_font('DejaVu', 'B' if changed else '', 7)
        
        pdf.cell(col_w[0], h, num, border=1, fill=fill, align='C')
        pdf.cell(col_w[1], h, name, border=1, fill=fill, align='L')
        pdf.cell(col_w[2], h, qty, border=1, fill=fill, align='C')
        pdf.cell(col_w[3], h, unit, border=1, fill=fill, align='C')
        pdf.cell(col_w[4], h, old_price, border=1, fill=fill, align='C')
        pdf.cell(col_w[5], h, new_price, border=1, fill=fill, align='C')
        pdf.cell(col_w[6], h, old_sum_str, border=1, fill=fill, align='C')
        pdf.cell(col_w[7], h, new_sum_str, border=1, fill=fill, align='C')
        pdf.ln()
    
    # Итоговая строка
    pdf.set_font('DejaVu', 'B', 8)
    pdf.set_fill_color(200, 200, 255)
    pdf.set_x(left_margin)
    
    old_total_f = f"{old_total:,}".replace(',', ' ')
    new_total_f = f"{new_total:,}".replace(',', ' ')
    diff = new_total - old_total
    diff_f = f"+{diff:,}".replace(',', ' ')
    
    pdf.cell(col_w[0]+col_w[1]+col_w[2]+col_w[3], 8, 'ИТОГО:', border=1, fill=True, align='R')
    pdf.cell(col_w[4], 8, '', border=1, fill=True, align='C')
    pdf.cell(col_w[5], 8, '', border=1, fill=True, align='C')
    pdf.cell(col_w[6], 8, old_total_f, border=1, fill=True, align='C')
    pdf.cell(col_w[7], 8, new_total_f, border=1, fill=True, align='C')
    pdf.ln(12)
    
    # Пояснения
    pdf.set_x(left_margin)
    pdf.set_font('DejaVu', 'B', 9)
    pdf.cell(0, 5, 'Пояснения к перерасчёту:', align='L')
    pdf.ln(6)
    
    font_size = 7.5
    explanations = [
        (True, f"Строка 4 — Ступени, Площадка / Дуб сращенный (40 -> 50 мм)"),
        (False, f"  • Толщина щита увеличена с 40 мм до 50 мм"),
        (False, f"  • Материал: дуб сращенный. Коэффициент удорожания: x1,25 (+25%)"),
        (False, f"  • Источник: рыночные данные dvaduba.ru (СПб) — 620x2000 мм: 40мм=9 200 руб., 50мм=11 500 руб."),
        (False, f"  • 137 280 руб. -> 171 600 руб. (увеличение на 34 320 руб.)"),
        (False, ""),
        (True, f"Строка 5 — Ограждение / сосна. Поручень / Дуб (5,4 м.п.)"),
        (False, f"  • Балясины: сечение 40x40 мм -> 50x50 мм, коэффициент x1,5625 (+56,25%)"),
        (False, f"  • Столбы: сечение 80x80 мм -> 100x100 мм, коэффициент x1,5625 (+56,25%)"),
        (False, f"  • Поручень дубовый — без изменений (стоимость не привязана к сечению балясин/столбов)"),
        (False, f"  • 87 768 руб. -> 131 931 руб. (увеличение на 44 163 руб.)"),
        (False, ""),
        (True, f"Строка 6 — Балюстрада / сосна. Поручень / Дуб (1,2 м.п.)"),
        (False, f"  • Аналогично строке 5: балясины 40x40 -> 50x50 мм, столбы 80x80 -> 100x100 мм"),
        (False, f"  • 21 720 руб. -> 32 780 руб. (увеличение на 11 060 руб.)"),
        (False, ""),
        (True, f"Строка 7н (новая) — Балюстрада второго света 5,1 м.п.:"),
        (False, f"  • Материал и конфигурация: как строка 6 (балясины 50 мм, столбы 100 мм, поручень дуб)"),
        (False, f"  • Цена за м.п.: 27 317 руб. (как в пересчитанной строке 6)"),
        (False, f"  • 5,1 м.п. x 27 317 руб. = 139 317 руб."),
        (False, ""),
        (True, f"Строка 11 — Скидка 10% при оплате наличными:"),
        (False, f"  • Пересчитана как 10% от новой суммы поз. 1-10 + 7н: 669 889 руб. x 10% = 66 989 руб."),
        (False, f"  • -43 850 руб. -> -66 989 руб. (увеличение скидки на 23 139 руб.)"),
        (False, ""),
        (True, f"ИТОГОВОЕ УДОРОЖАНИЕ:"),
        (False, f"  Сумма по исходному КП (40 мм / 80 мм):  {old_total_f} руб."),
        (False, f"  Новая сумма (50 мм / 100 мм):          {new_total_f} руб."),
        (False, f"  Удорожание:                           {diff_f} руб. (+{diff/old_total*100:.1f}%)"),
    ]
    
    for bold, text in explanations:
        pdf.set_x(left_margin)
        if text == "":
            pdf.ln(2)
            continue
        if bold:
            pdf.set_font('DejaVu', 'B', font_size)
        else:
            pdf.set_font('DejaVu', '', font_size)
        pdf.cell(0, 4, text, align='L')
        pdf.ln(4)
    
    pdf.ln(5)
    
    # Подписи
    pdf.set_x(left_margin)
    pdf.set_font('DejaVu', 'B', 9)
    pdf.cell(0, 5, 'Подписи сторон:', align='L')
    pdf.ln(8)
    
    pdf.set_font('DejaVu', '', 9)
    y = pdf.get_y()
    pdf.set_xy(left_margin, y)
    pdf.cell(90, 5, 'Заказчик:', border=0)
    pdf.cell(90, 5, 'Исполнитель:', border=0)
    pdf.ln(10)
    
    pdf.cell(90, 5, '_______________________', border=0)
    pdf.cell(90, 5, '_______________________', border=0)
    pdf.ln(5)
    pdf.set_font('DejaVu', '', 7)
    pdf.cell(90, 4, '(подпись)', align='C')
    pdf.cell(90, 4, '(подпись)', align='C')
    pdf.ln(8)
    
    pdf.set_font('DejaVu', '', 9)
    pdf.cell(90, 5, '_______________________', border=0)
    pdf.cell(90, 5, '_______________________', border=0)
    pdf.ln(5)
    pdf.set_font('DejaVu', '', 7)
    pdf.cell(90, 4, '(расшифровка)', align='C')
    pdf.cell(90, 4, '(расшифровка)', align='C')
    pdf.ln(8)
    
    pdf.set_font('DejaVu', '', 9)
    pdf.cell(90, 5, '_______________________', border=0)
    pdf.cell(90, 5, '_______________________', border=0)
    pdf.ln(5)
    pdf.set_font('DejaVu', '', 7)
    pdf.cell(90, 4, '(дата)', align='C')
    pdf.cell(90, 4, '(дата)', align='C')

    output_path = '/opt/data/kp_50mm_100mm.pdf'
    pdf.output(output_path)
    print(f'PDF сохранён: {output_path}')
    print(f'Размер файла: {os.path.getsize(output_path)} байт')

if __name__ == '__main__':
    build_pdf()
