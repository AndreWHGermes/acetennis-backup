#!/usr/bin/env python3
"""Генератор HTML-таблицы для Telegram (с последующим скриншотом).

Создаёт HTML-файл с таблицей по спецификации HermesPC:
- border-radius: 18px
- #efefef заголовок, #ffffff ячейки
- #d9d9d9 границы 1px
- padding 18px

Использование:
  python3 table-gen.py "Тариф|Цена|Срок" "Стандарт|5 000|30 дней" "Премиум|12 000|90 дней"
  
Результат: /opt/data/table_output.html — открыть в браузере → скриншот → MEDIA:
"""

import sys
import os

HEADER_ROW = """  <thead>
    <tr>
{}
    </tr>
  </thead>"""

BODY_ROW = """  <tr>
{}
  </tr>"""

CELL = '      <th>{}</th>' if '__HEADER__' else '      <td>{}</td>'

def make_cell(text, header=False):
    tag = 'th' if header else 'td'
    return f'      <{tag}>{text}</{tag}>'

def generate(rows):
    if not rows:
        return ''
    headers = rows[0].split('|')
    data_rows = rows[1:]
    
    html = []
    html.append("""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
body { margin:0; padding:20px; background:#ffffff; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif; font-size:14px; }
.report { border:1px solid #d9d9d9; border-radius:18px; overflow:hidden; background:#ffffff; }
table { width:100%; border-collapse:collapse; }
th { background:#efefef; padding:18px; font-weight:600; text-align:left; border-right:1px solid #d9d9d9; color:#222; }
td { background:#ffffff; padding:18px; border-top:1px solid #d9d9d9; border-right:1px solid #d9d9d9; vertical-align:top; color:#333; }
th:last-child, td:last-child { border-right:none; }
</style></head><body>
<div class="report">
<table>""")
    
    # Header row
    html.append('  <thead>\n    <tr>')
    for h in headers:
        html.append(f'      <th>{h.strip()}</th>')
    html.append('    </tr>\n  </thead>')
    
    # Body rows
    html.append('  <tbody>')
    for row in data_rows:
        cells = row.split('|')
        html.append('    <tr>')
        for c in cells:
            html.append(f'      <td>{c.strip()}</td>')
        html.append('    </tr>')
    html.append('  </tbody>')
    
    html.append("""</table>
</div>
</body></html>""")
    
    return '\n'.join(html)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: table-gen.py "H1|H2" "R1C1|R1C2" "R2C1|R2C2"')
        sys.exit(1)
    
    html = generate(sys.argv[1:])
    out_path = '/opt/data/table_output.html'
    with open(out_path, 'w') as f:
        f.write(html)
    print(f'✅ Saved to {out_path}')
    print(f'📐 {len(sys.argv[1:])-1} data rows, {len(sys.argv[1].split("|"))} columns')
