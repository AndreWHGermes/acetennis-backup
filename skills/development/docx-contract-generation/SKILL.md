---
name: docx-contract-generation
title: DOCX Contract Generation
description: Fill Russian contract templates (Договор подряда, Приложения) using python-docx. Templates from user, data from КП.
category: development
tags: [python-docx, договор, contract, template, docx]
---

# DOCX Contract Generation

Generate filled contract DOCX files from user-provided DOCX templates using `python-docx`. Russian contract workflow: Договор подряда + Приложения №1 (Спецификация), №2 (Доп. работы), №3 (Сроки).

## Workflow

1. **Extract both templates** — user provides contract template + appendices template
2. **Determine data** — counterparty details, КП items, payment schedule, address, сроки
3. **Generate separate files** — NEVER merge into one. User prefers two files.
4. **Fill using high-level API only** — NO raw XML deep-copy between documents.

## python-docx Patterns

### Replace text across runs
```python
def replace_in_paragraphs(doc, old, new):
    for p in doc.paragraphs:
        if old in p.text:
            for r in p.runs:
                if old in r.text:
                    r.text = r.text.replace(old, new)
```

### Fill table cell
```python
cell = table.rows[ri].cells[ci]
cell.paragraphs[0].clear()
cell.paragraphs[0].add_run('text').font.size = Pt(8)
```

### Add table rows
```python
from copy import deepcopy
last_tr = table.rows[-1]._tr
table._tbl.append(deepcopy(last_tr))
new_row = table.rows[-1]
# clear and fill new_row.cells[ci]
```

### Remove empty table rows
```python
for row in reversed([r for r in table.rows if all(c.text.strip()=='' for c in r.cells)]):
    row._tr.getparent().remove(row._tr)
```

### Remove runs of 3+ empty paragraphs
```python
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)
ps = list(doc.element.body.iterchildren(w('p')))
i, to_remove = 0, []
while i < len(ps):
    if not any(t.strip() for t in ps[i].itertext()):
        rs, re = i, i
        while re < len(ps) and not any(t.strip() for t in ps[re].itertext()): re += 1
        if re - rs >= 3:
            to_remove.extend(ps[rs+1:re])
        i = re
    else: i += 1
for p in to_remove: doc.element.body.remove(p)
```

### Compact spacing via XML
```python
pPr = p_elem.find(w('pPr'))
pPr = pPr if pPr is not None else etree.SubElement(p_elem, w('pPr'))
sp = pPr.find(w('spacing'))
sp = sp if sp is not None else etree.SubElement(pPr, w('spacing'))
sp.set(w('before'), '20'); sp.set(w('after'), '20'); sp.set(w('line'), '240')
```

## Pitfalls

1. **No XML deep-copy between docs** — styles/numbering/relationships don't transfer.
2. **Text split across runs** — one paragraph's text may be in N runs. Use `p.text` to search, iterate `p.runs` to replace.
3. **Address underscores** — template has `____________________________________`, replace exactly.
4. **File paths** — original templates have spaces/parens; find exact paths in cache directory.
5. **Font size** — table cells 7-8pt, body 9pt for A4 fit.

## User Preferences

- Two separate files (never merged)
- Compact: remove runs of 3+ empty paras, reduce font, tight spacing
- Phone format: `+7 XXX XXX-XX-XX (Name)`
- Dates: `DD.MM.YYYY`
- Payment stages as plain text paragraphs
