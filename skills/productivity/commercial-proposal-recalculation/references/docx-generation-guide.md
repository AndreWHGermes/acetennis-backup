# DOCX Generation Guide for python-docx

## Quick Reference

```python
import sys
sys.path.insert(0, '/tmp/pdf_venv/lib/python3.13/site-packages')
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()

# Page margins
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2)

# Default font
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

# Save
output_path = '/opt/data/output.docx'
doc.save(output_path)
```

## Key Patterns

### Headings / Section Titles
```python
p = doc.add_paragraph()
run = p.add_run('Текст заголовка')
run.bold = True
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)  # dark blue
```

### Inline Bold
```python
run = p.add_run('Было: ')
run.bold = True
p.add_run('обычный текст')
```

### Tables
```python
table = doc.add_table(rows=3, cols=4)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER

# Header row
headers = ['№', 'Позиция', 'Было', 'Стало']
for i, h in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = h
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(9)

# Data rows
data = [['1', 'Ступени', '137 280', '171 600']]
for r_idx, row_data in enumerate(data):
    for c_idx, val in enumerate(row_data):
        cell = table.rows[r_idx + 1].cells[c_idx]
        cell.text = val
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(9)

# Adding a row dynamically
row = table.add_row()
row.cells[0].text = 'Итого'
```

### Bullet Lists
```python
doc.add_paragraph('• Текст пункта', style='List Bullet')
```

### Numbered Lists
```python
doc.add_paragraph('Текст', style='List Number')
```

### Italic / Small text
```python
p = doc.add_paragraph('пояснение')
run = p.runs[0]
run.font.italic = True
run.font.size = Pt(9)
```

### Paragraph Alignment
```python
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
```

## Document Structure for Client Letter

```
1. Заголовок (обращение) — центрированный, bold, 14pt, тёмно-синий
2. Вступление — обычный текст
3. Разделы 1..N — каждый с заголовком и содержимым:
   - заголовок раздела: bold, 12pt, тёмно-синий
   - "Было:" / "Стало:" с жирными метками
   - таблица с цифрами (если нужно)
   - пояснение обычным текстом
4. Добавление новых позиций (аналогично)
5. Перерасчёт зависимых скидок
6. Итоговый расчёт — центрированный заголовок + таблица
7. Сводная таблица изменений
8. Заключение
9. Подпись
```

## Running
```bash
/tmp/pdf_venv/bin/pip install python-docx
/tmp/pdf_venv/bin/python3 /opt/data/generate_docx.py
```

## Common Issues
- **ImportError: No module named 'docx'** — библиотека не установлена в venv (pip install python-docx)
- **Таблица некрасивая** — используйте `style='Light Grid Accent 1'`, это самый чистый встроенный стиль
- **Таблица не по центру** — `table.alignment = WD_TABLE_ALIGNMENT.CENTER`
