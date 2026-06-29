#!/usr/bin/env python3
"""
Шаблон письма-пояснения клиенту в PDF.

Использование:
  /tmp/pdf_venv/bin/python3 этот_файл.py

Структура:
  - Обращение → вступление → разделы изменений → итог → резюме
  - БЕЗ подписей, «с уважением» и «если есть вопросы»
"""

import os, sys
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
        self.lm = 20  # left margin

    def header(self):
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', '', 7)
        self.cell(0, 10, f'— {self.page_no()} —', align='C')

    # ---- helper methods ----
    def title(self, text, size=14, color=(0x1F, 0x3A, 0x5F)):
        self.set_font('DejaVu', 'B', size)
        self.set_text_color(*color)
        self.cell(0, 7, text, align='L')
        self.ln(8)

    def section(self, text):
        self.ln(2)
        self.set_font('DejaVu', 'B', 12)
        self.set_text_color(0x1F, 0x3A, 0x5F)
        self.cell(0, 6, text, align='L')
        self.ln(7)

    def text(self, text, size=10):
        self.set_font('DejaVu', '', size)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, text, align='L')
        self.ln(1)

    def label(self, text):
        """Жирная метка (Было:/Стало:) на одной строке с текстом"""
        self.set_font('DejaVu', 'B', 10)
        self.set_text_color(0, 0, 0)
        self.cell(self.lm, 5, '', align='L')
        w = self.get_string_width(text) + 2
        self.cell(w, 5, text, align='L')
        self.ln(6)

    def bullet(self, text, size=10):
        self.set_font('DejaVu', '', size)
        self.set_text_color(0, 0, 0)
        self.set_x(self.lm + 6)
        self.cell(3, 5, '•', align='L')
        self.multi_cell(0, 5, text, align='L')
        self.set_x(self.lm)

    def numbered(self, num, text, size=10):
        self.set_font('DejaVu', '', size)
        self.set_text_color(0, 0, 0)
        self.set_x(self.lm + 6)
        self.multi_cell(0, 5, f'{num}) {text}', align='L')
        self.set_x(self.lm)

    def table_header(self, col_w, headers):
        self.set_font('DejaVu', 'B', 8)
        self.set_fill_color(210, 210, 210)
        self.set_text_color(0, 0, 0)
        for h, w in zip(headers, col_w):
            self.cell(w, 7, h, border=1, fill=True, align='C')
        self.ln()

    def table_row(self, col_w, data, size=8):
        self.set_font('DejaVu', '', size)
        self.set_text_color(0, 0, 0)
        for w, val in zip(col_w, data):
            self.cell(w, 6, val, border=1, align='C')
        self.ln()

    def table_total(self, col_w, label, value, color=(0xCC, 0, 0)):
        """Итоговая строка с цветом"""
        self.set_font('DejaVu', 'B', 9)
        self.set_fill_color(200, 200, 255)
        self.set_text_color(*color)
        self.cell(sum(col_w[:-1]), 7, label, border=1, fill=True, align='R')
        self.cell(col_w[-1], 7, value, border=1, fill=True, align='C')
        self.ln(8)


# ===== ПОСТРОЕНИЕ ДОКУМЕНТА =====

def build(pdf):
    pdf.ln(5)
    pdf.title('Уважаемый клиент!', 14)

    pdf.text('В связи с корректировкой проекта лестницы были внесены изменения '
             'в спецификацию материалов и комплектующих (Приложение №1 к договору №2904). '
             'Ниже приведён подробный перечень изменений и перерасчёт стоимости.')

    # === Раздел 1 ===
    pdf.section('1. Увеличение толщины ступеней')
    pdf.label('Было:')
    pdf.text('Ступени и площадка — дуб сращенный, толщина 40 мм')
    pdf.label('Стало:')
    pdf.text('Ступени и площадка — дуб сращенный, толщина 50 мм')
    pdf.text('Увеличение толщины на 10 мм (+25%) привело к удорожанию материала '
             'на 34 320 руб. (расчёт на основании рыночных коэффициентов по Санкт-Петербургу).')

    # === Раздел 2 ===
    pdf.section('2. Увеличение сечения балясин и столбов в ограждении')
    pdf.label('Было:')
    pdf.bullet('Балясины — сечение 40×40 мм')
    pdf.bullet('Столбы — сечение 80×80 мм')
    pdf.label('Стало:')
    pdf.bullet('Балясины — сечение 50×50 мм')
    pdf.bullet('Столбы — сечение 100×100 мм')
    pdf.text('Данные изменения затронули следующие позиции:')

    col_w = [50, 30, 30, 30]
    pdf.table_header(col_w, ['Позиция', 'Было', 'Стало', 'Удорожание'])
    pdf.table_row(col_w, ['Ограждение (5,4 м.п.)', '87 768 руб.', '131 931 руб.', '+44 163 руб.'])
    pdf.table_row(col_w, ['Балюстрада (1,2 м.п.)', '21 720 руб.', '32 780 руб.', '+11 060 руб.'])
    pdf.ln(1)
    pdf.text('Примечание: поручень дубовый остался без изменений. Удорожание связано '
             'только с увеличением сечения балясин и столбов (объём материала +56%).')

    # === Раздел 3 ===
    pdf.section('3. Добавление балюстрады второго света')
    pdf.text('В проект добавлена новая позиция — балюстрада второго света '
             'протяжённостью 5,1 погонных метров, выполненная в той же конфигурации материалов:')
    pdf.bullet('Балясины — сечение 50×50 мм')
    pdf.bullet('Столбы — сечение 100×100 мм')
    pdf.bullet('Поручень — дуб сращенный')
    pdf.ln(1)
    pdf.set_font('DejaVu', 'B', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, 'Стоимость дополнительной балюстрады: 139 317 руб.', align='L')
    pdf.ln(7)

    # === Раздел 4 ===
    pdf.section('4. Перерасчёт скидки')
    pdf.text('Скидка 10% при оплате наличными пересчитана пропорционально от новой суммы всех позиций:')
    pdf.bullet('Было: −43 850 руб.')
    pdf.bullet('Стало: −66 989 руб.')
    pdf.bullet('Увеличение скидки: −23 139 руб. (дополнительная выгода для клиента)')

    # === ИТОГ ===
    pdf.ln(3)
    pdf.title('ИТОГОВЫЙ РАСЧЁТ', 13)

    col_w2 = [80, 55]
    pdf.table_header(col_w2, ['Показатель', 'Сумма'])
    pdf.table_row(col_w2, ['Стоимость по исходной спецификации', '392 000 руб.'], 9)
    pdf.table_row(col_w2, ['Стоимость с учётом всех изменений', '597 721 руб.'], 9)
    pdf.table_total(col_w2, 'Удорожание', '+205 721 руб. (+52,5%)')

    # === СВОДНАЯ ТАБЛИЦА ===
    pdf.title('Сводная таблица изменений', 12)

    col_w3 = [10, 55, 50, 30]
    pdf.table_header(col_w3, ['№', 'Позиция', 'Изменение', 'Удорожание'])
    pdf.table_row(col_w3, ['4', 'Ступени дуб сращенный', '40 мм → 50 мм', '+34 320 руб.'], 7)
    pdf.table_row(col_w3, ['5', 'Ограждение (5,4 м.п.)', 'Балясины 40→50 мм\nСтолбы 80→100 мм', '+44 163 руб.'], 7)
    pdf.table_row(col_w3, ['6', 'Балюстрада (1,2 м.п.)', 'Балясины 40→50 мм\nСтолбы 80→100 мм', '+11 060 руб.'], 7)
    pdf.table_row(col_w3, ['7н', 'Балюстрада второго света (5,1 м.п.)', 'Новая позиция', '+139 317 руб.'], 7)
    pdf.table_row(col_w3, ['11', 'Скидка 10%', 'Пересчитана от новой суммы', '−23 139 руб.*'], 7)
    pdf.ln(1)

    pdf.set_font('DejaVu', '', 8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 4, '* Скидка увеличена пропорционально новой стоимости — дополнительная выгода для клиента.', align='L')
    pdf.ln(6)

    # === РЕЗЮМЕ ===
    pdf.set_text_color(0, 0, 0)
    pdf.title('Резюме:', 11, (0, 0, 0))
    pdf.text('Общее удорожание проекта составило 205 721 руб. (+52,5% от исходной стоимости). '
             'Увеличение связано с тремя факторами:')
    pdf.numbered(1, 'Усиление ступеней с 40 мм до 50 мм (повышение надёжности и долговечности);')
    pdf.numbered(2, 'Увеличение сечения балясин (40→50 мм) и столбов (80→100 мм) в существующих ограждениях;')
    pdf.numbered(3, 'Добавление балюстрады второго света протяжённостью 5,1 м.п.')
    # КОНЕЦ документа — без подписей и «с уважением»


if __name__ == '__main__':
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    pdf.set_left_margin(pdf.lm)
    pdf.set_x(pdf.lm)
    build(pdf)

    output = '/opt/data/pismo_klientu.pdf'
    pdf.output(output)
    print(f'PDF: {output} ({os.path.getsize(output)} bytes)')
