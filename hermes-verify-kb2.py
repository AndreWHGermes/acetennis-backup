#!/usr/bin/env python3
"""Ad-hoc verification: go2-pro-knowledge-base.md content integrity check."""
import os, sys

KB_PATH = "/opt/data/go2-pro-knowledge-base.md"
errors = []
warnings = []

if not os.path.exists(KB_PATH):
    print("❌ FAIL: File does not exist")
    sys.exit(1)

size = os.path.getsize(KB_PATH)
with open(KB_PATH, "r", encoding="utf-8") as f:
    content = f.read()
lines = content.split("\n")
print(f"✅ File exists: {size} bytes, {len(lines)} lines")

required_sections = [
    "Краткое резюме проекта", "Ключевые цифры", "Структура бизнеса",
    "Пакеты и цены", "План действий", "Контакты и ссылки",
    "Глоссарий терминов", "Узкие места и риски", "Офферы", "MVP Tech Stack",
]
for section in required_sections:
    if section not in content:
        errors.append(f"Missing section: '{section}'")
    else:
        print(f"  ✅ Section: {section}")

key_data = ["3 юнита", "~1 814 000", "~3 месяца", "404%", "11 491 200",
    "7 327 320", "Go2 Pro", "Unitree", "B2B", "B2C", "39 900", "7 900",
    "149 900", "199 900", "UGC-петля", "оператор", "АКБ", "CAC", "LTV",
    "ROI", "structural risk", "Bus Factor", "Tilda", "Битрикс24", "ЮKassa",
    "бизнес-план", "архитектурный отчёт",
    "Scout", "RLM Analyst", "Growth Agent", "Architect Agent",
    "Geo-fence", "SDK", "Up-sell", "ЗИП"]
for d in key_data:
    if d not in content:
        warnings.append(f"Missing data: '{d}'")

table_count = content.count("|---|")
print(f"  ✅ Tables: {table_count} separators")

print()
if errors:
    for e in errors:
        print(f"❌ {e}")
    print(f"\n❌ FAILED — {len(errors)} errors")
    sys.exit(1)
if warnings:
    for w in warnings:
        print(f"⚠️  {w}")
    print(f"\n⚠️  PASSED with {len(warnings)} warnings")
else:
    print("✅ VERIFICATION PASSED — all checks OK")
