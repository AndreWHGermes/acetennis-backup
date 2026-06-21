# Session 2026-06-10: Stairs Project Document Generation

## Context

Client: Слякаев Артур Николаевич
Contractor: ИП Никандров Леонид Александрович (LoftBro, premium stairs)
Contract: №167 от 14.04.2025

## Documents Generated

1. **1_Prilozhenie_na_oplatu.docx** — Payment appendix for remaining balance
2. **2_Akt_dostavki.docx** — Delivery act for finished staircases
3. **3_Akt_montazhnykh_rabot.docx** — Installation work completion act

## Data Flow

From user voice message (dictated):
- "Остаток за лестницы по договору" = 40 000 ₽
- "Лестница 1-2 (подсветка)" = 38 400 ₽
- "Лестница 2-3 (подсветка)" = 29 000 ₽
- After clarification: "Лестница 1-2 это 38.4, вторая лестница 2-3 = 29 000"
- "Монтаж пробки-замена" = 15 000 ₽
- **Total: 122 400 ₽**

## Template Extraction

From `Дополнительное_соглашение_Артур_Чаща_2.pdf`:
- Logo: 3 parallelogram shapes + "LOFT BRO" + "premium stairs" (golden yellow)
- Logo position: top-left, ~4.5cm wide
- Contractor info: top-right — city/INN/short-name
- Body font: Calibri, 10-11pt
- Signature table: 2 columns (Client left, Contractor right), full grid borders
- Contract details: 3 blocks — INN/OGRNIP, bank details (Точка), phone/email
- Signature line: "_____________ / LastName I.O. /"

## Generation Code

See `generate_docs.py` for the full script structure. Key function patterns:

- `add_header_table(doc, logo_path, contractor)` — splitted logo left + info right
- `set_signature_table(doc, client_name, contractor)` — 2-col table with full bank details
- `set_cell(cell, text, bold, size)` — clean cell population helper
- `set_cell` is NOT an override — it's a helper function in the script. After calling `set_cell`, further `.add_run()` calls on the same paragraph work normally (they append).

## Pitfalls Found

- **Logo is LAST image, not first** — `page.get_images()` returns images bottom-to-top Z-order. The stamp is first, logo is last.
- **`set_cell` clears and resets** — `cell.text = ""` before adding runs. Chain text within one `set_cell` call or use `add_run` after it.
- **Delivery act has different table columns** than payment appendix — 4 columns (№, Item, Qty, Notes) vs 3 columns (№, Item, Amount).
- **"М.П."** only in installation act, not in payment appendix. The client didn't request it for the payment doc.
