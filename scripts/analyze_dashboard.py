#!/usr/bin/env python3
"""Analyze current dashboard structure."""
import json, re

with open("/var/www/dashboard/index.html") as f:
    html = f.read()

# Навигация
nav_items = re.findall(r'<div class="nav-item[^"]*"[^>]*>(.*?)</div>', html, re.DOTALL)
print("=== НАВИГАЦИЯ (sidebar) ===")
for item in nav_items:
    text = re.sub(r'<[^>]+>', '', item).strip()
    print(f"  {text}")

print()

# Вкладки
tabs = re.findall(r'class="tab-content[^"]*" id="([^"]+)"', html)
print("=== ВКЛАДКИ ===")
for t in tabs:
    print(f"  {t}")

print()

# Заголовки
headers = re.findall(r'<h1[^>]*>(.*?)</h1>', html)
print("=== ЗАГОЛОВКИ ===")
for h in headers:
    print(f"  {re.sub(r'<[^>]+>', '', h).strip()}")

print()

# Render functions
renders = re.findall(r'function (render\w+)', html)
print("=== RENDER ФУНКЦИИ ===")
for r in renders:
    print(f"  {r}")

print()

# Стили — основные цвета и переменные
colors = re.findall(r'--\w+:\s*#[0-9a-fA-F]+', html)
print("=== ЦВЕТОВАЯ СХЕМА ===")
for c in colors[:15]:
    print(f"  {c}")

print()

# Размер index.html
print(f"Размер index.html: {len(html)} символов, {len(html.splitlines())} строк")
