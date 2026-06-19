# DOCX Editing Recipe — Quick Value Change

## Pattern: change a number + recalculate total

### Read
```bash
uv run python3 -c "
from docx import Document
doc = Document('file.docx')
for i, p in enumerate(doc.paragraphs):
    if p.text.strip(): print(f'{i}|{p.text}')
for ti, table in enumerate(doc.tables):
    print(f'Table {ti}:')
    for ri, row in enumerate(table.rows):
        cells = [cell.text for cell in row.cells]
        print(f'  Row {ri}: {cells}')
"
```

### Edit
```python
# Change cell value
cell = doc.tables[1].rows[1].cells[2]  # table 1, row 1, col 2
p = cell.paragraphs[0]
p.clear()
run = p.add_run('23 000')
run.font.size = Pt(11)

# Recalculate total
new_total = 23000 + 38400 + 29000 + 15000  # sum all rows
cell_total = doc.tables[1].rows[5].cells[2]  # итого cell
p = cell_total.paragraphs[0]
p.clear()
run = p.add_run(f'{new_total:,}'.replace(',', ' '))
run.font.size = Pt(11)
run.font.bold = True

doc.save('file_fixed.docx')
```

### Send back
Send the fixed file via MEDIA: path — Telegram native file delivery.
