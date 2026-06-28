#!/usr/bin/env python3
"""Ad-hoc verification: go2-pro-knowledge-base.md content integrity check."""
import os
import sys

KB_PATH = "/opt/data/go2-pro-knowledge-base.md"
errors = []
warnings = []

# 1. File existence and size
if not os.path.exists(KB_PATH):
    print("❌ FAIL: File does not exist")
    sys.exit(1)

size = os.path.getsize(KB_PATH)
if size < 5000:
    errors.append(f"File too small ({size} bytes, expected >5000)")

# 2. Read content
with open(KB_PATH, "r", encoding="utf-8") as f:
    content = f.read()

lines = content.split("\n")
print(f"✅ File exists: {size} bytes, {len(lines)} lines")

# 3. Check all required sections (by header)
required_sections = [
    "Краткое резюме проекта",
    "Ключевые цифры",
    "Структура бизнеса",
    "Пакеты и цены",
    "План действий",
    "Контакты и ссылки",
    "Глоссарий терминов",
    "Узкие места и риски",
    "Офферы",
    "MVP Tech Stack",
]

for section in required_sections:
    if section not in content:
        errors.append(f"Missing section: '{section}'")
    else:
        print(f"  ✅ Section found: {section}")

# 4. Check key data points (financial KPIs)
key_data = [
    "3 юнита",
    "~1 814 000",
    "~3 месяца",
    "404%",
    "11 491 200",
    "7 327 320",
    "Go2 Pro",
    "Unitree",
    "B2B",
    "B2C",
    "39 900",
    "7 900",
    "149 900",
    "199 900",
    "UGC-петля",
    "оператор",
    "АКБ",
    "CAC",
    "LTV",
    "ROI",
    "structural risk",
    "Bus Factor",
    "Tilda",
    "Битрикс24",
    "ЮKassa",
    "бизнес-план",
    "архитектурный отчёт",
]

for datum in key_data:
    if datum not in content:
        warnings.append(f"Missing key data point: '{datum}'")

# 5. Verify table structure
if "|---|" not in content:
    errors.append("No Markdown tables found")
else:
    table_count = content.count("|---|")
    print(f"  ✅ Tables detected ({table_count} table separators)")

# 6. Verify glossary presence
glossary_terms = ["Go2 Pro", "CAPEX", "OPEX", "SDK", "UGC", "ЗИП", "Geo-fence", "Up-sell"]
for term in glossary_terms:
    if f"**{term}**" not in content:
        warnings.append(f"Glossary term not bold-formatted: '{term}'")

# Summary
print()
if errors:
    for e in errors:
        print(f"❌ ERROR: {e}")
    print(f"\n❌ VERIFICATION FAILED — {len(errors)} error(s)")
    sys.exit(1)

if warnings:
    for w in warnings:
        print(f"⚠️  WARNING: {w}")
    print(f"\n⚠️  VERIFICATION PASSED with {len(warnings)} warning(s)")
else:
    print("✅ VERIFICATION PASSED — all checks OK")

sys.exit(0 if not errors else 1)
