# Modify & Regenerate Допсоглашение (data JSON lost)

When the user asks to modify a generated `.docx` and the original data JSON
wasn't saved alongside it — extract the data from the docx, rebuild the JSON,
edit, and re-run the generator.

## Step 1: Extract current data from the .docx

```python
from docx import Document

doc = Document("Dopsogl_xxx.docx")

# Print all paragraphs
for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if text:
        # Identify bold runs
        bolds = any(r.bold for r in p.runs if r.text.strip())
        print(f"[{i}] {'**' if bolds else '  '} {text}")

# Print tables
for ti, table in enumerate(doc.tables):
    print(f"Table {ti}: {len(table.rows)} rows x {len(table.columns)} cols")
    for ri, row in enumerate(table.rows):
        for ci, cell in enumerate(row.cells):
            if cell.text.strip():
                print(f"  [{ri},{ci}] {cell.text.strip()}")
```

## Step 2: Rebuild the data dict

From the paragraph output, reconstruct:

- `contract_no` — from "К договору № XXXX"
- `contract_date` — from "от ДД.ММ.ГГГГ г."
- `sign_date` — from "Дата подписания: «...»"
- `contractor.*` — from "Исполнитель: ФИО, ДД.ММ.ГГГГ г., паспорт ..."
- `client.*` — from "Заказчик: ФИО, ..." (leave blanks if `_____`)
- `subject` — from the bold paragraph before items (with trailing `:` stripped)
- `items` — numbered items + blank separators + `Итого`/`—` headers
- `total` + `total_text` — from "Итого с учетом скидки: N руб. ( ... )"
- `payments` + `payment_labels` — from the payment lines

## Step 3: Write JSON + regenerate

```python
import json

data = { ... }  # reconstructed

with open("/tmp/dopsogl_data.json", "w") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# Regenerate
# uv run python3 scripts/make_dopsogl.py /tmp/dopsogl_data.json
```

**Always save the JSON alongside the docx** after generation —
`Dopsogl_xxx.json` next to `Dopsogl_xxx.docx` — so this extraction
is never needed twice.

## Payment annotation pattern

To mark a payment stage as paid, append ` — ОПЛАЧЕНО` to the `amount_text`:

```python
"payments": [
    ("15 000", "пятнадцать тысяч рублей 00 коп — ОПЛАЧЕНО"),
    ("80 000", "восемьдесят тысяч рублей 00 коп"),
],
```

Renders as: `1-й этап: 15 000 руб. (пятнадцать тысяч рублей 00 коп — ОПЛАЧЕНО)`
