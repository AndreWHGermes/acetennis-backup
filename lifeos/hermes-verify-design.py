#!/usr/bin/env python3
"""Ad-hoc verification: check DESIGN.md content integrity."""
import os, sys

filepath = "/opt/data/lifeos/DESIGN.md"
errors = []
warnings = []

if not os.path.exists(filepath) or not os.path.isfile(filepath):
    print(f"FAIL: {filepath} not found"); sys.exit(1)
print(f"PASS: {filepath} exists")

size = os.path.getsize(filepath)
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()
lines = content.split("\n")
print(f"INFO: {size} bytes, {len(lines)} lines")
if size < 10000:
    errors.append(f"Too small: {size} bytes")

if not content.startswith("#"):
    errors.append("No initial heading")
else:
    print("PASS: Starts with heading")

required = [
    "Общая структура дашборда", "Header", "Навигация", "Сегодня",
    "Задачи (Tasks)", "Календарь (Calendar)", "Стратегия",
    "Финансы (Finance)", "Повторяющиеся задачи", "Telegram Mini App",
    "Responsive", "Цветовая схема", "Потоки данных",
    "#65b730", "#1d3454", "Inter", "Material 3",
]
missing = [k for k in required if k not in content]
if missing:
    errors.extend(f"Missing: '{m}'" for m in missing)
else:
    print(f"PASS: {len(required)} required items found")

try:
    content.encode("utf-8")
    print("PASS: UTF-8")
except UnicodeEncodeError as e:
    errors.append(f"UTF-8: {e}")

if content.count("```") % 2 != 0:
    warnings.append("Unbalanced ``` fences")

for c in ["#65b730", "#1d3454", "#ffffff", "#f5f7fa"]:
    (print(f"PASS: Color {c}") if c in content
     else warnings.append(f"Missing color {c}"))

for t in ["today", "tasks", "calendar", "strategy", "finance"]:
    (print(f"PASS: Tab '{t}'") if t in content.lower()
     else warnings.append(f"Missing tab ref '{t}'"))

if '"brand"' in content:
    print("PASS: Design tokens JSON found")

print("\n" + "=" * 50)
if errors:
    print(f"VERIFICATION: FAILED — {len(errors)} error(s)")
    for e in errors: print(f"  ✗ {e}")
    sys.exit(1)
print("VERIFICATION: PASSED")
if warnings:
    print(f"  ({len(warnings)} warning(s))")
    for w in warnings: print(f"  ⚠ {w}")
print("=" * 50)
print("Ad-hoc verification — not a test suite.")

# Write result to a marker file for traceability
result_path = os.path.join(os.path.dirname(filepath), "hermes-verify-result.txt")
with open(result_path, "w") as rf:
    rf.write(f"status=passed\nerrors={len(errors)}\nwarnings={len(warnings)}\nfile={filepath}\nsize={size}\nlines={len(lines)}\n")
print(f"Result marker written to {result_path}")
