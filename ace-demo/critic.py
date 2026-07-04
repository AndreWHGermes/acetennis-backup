#!/usr/bin/env python3
"""Critic — проверка качества дизайн-примера Бизнес-Машины.

Запуск: python3 /opt/data/ace-demo/critic.py
Проверяет HTML на соответствие Material 3 стандартам.
"""
import re, sys, os

def check_file(path):
    if not os.path.exists(path):
        print(f"❌ Файл не найден: {path}")
        return False
    
    with open(path) as f:
        html = f.read()
    
    issues = []
    passes = []
    
    # 1. Подключён ли design-tokens.css
    if 'design-tokens.css' in html:
        passes.append("✅ design-tokens.css подключён")
    else:
        issues.append("❌ design-tokens.css не подключён")
    
    # 2. Есть ли var(--md-*) токены
    md_vars = set(re.findall(r'var\(--md-[a-z0-9-]+\)', html))
    if len(md_vars) >= 5:
        passes.append(f"✅ Использует Material 3 токены ({len(md_vars)} уникальных: {', '.join(sorted(md_vars)[:8])}...)")
    else:
        issues.append(f"❌ Мало Material 3 токенов ({len(md_vars)} найдено)")
    
    # 3. Нет ли хардкоженных цветов (кроме токенов)
    hardcoded_colors = re.findall(r'#[0-9a-fA-F]{6}', html)
    exempt = ['#65b730', '#1d3454', '#2563eb', '#dc2626', '#ffffff', '#000000',
              '#f5f7fa', '#f2f5f0', '#e2e8f0', '#94a3b8',
              '#3A4F6E', '#4D6589', '#6B83A3', '#E9EDF3', '#F0F3F8',
              '#82B343', '#9CC85E', '#B8DB80', '#D4E9B0', '#E8F3D6', '#6A9635',
              '#1A202C', '#4A5568']
    actual_hardcoded = [c for c in hardcoded_colors if c.upper() not in [x.upper() for x in exempt]]
    if actual_hardcoded:
        issues.append(f"❌ Хардкоженные цвета (не через токены): {', '.join(set(actual_hardcoded))}")
    else:
        passes.append("✅ Нет хардкоженных цветов — все через токены")
    
    # 4. Шрифт Inter
    if 'Inter' in html or 'Inter' in html:
        passes.append("✅ Подключён Inter")
    else:
        issues.append("❌ Inter не подключён")
    
    # 5. Есть ли hover-эффекты
    if ':hover' in html:
        passes.append("✅ Есть hover-эффекты")
    else:
        issues.append("❌ Нет hover-эффектов")
    
    # 6. Типографика
    if '--md-display' in html or '--md-headline' in html or ('font-size' in html and 'var(--md-' in html):
        passes.append("✅ Использует типографические токены")
    else:
        issues.append("❌ Нет типографических токенов")
    
    # 7. Отступы
    if '--md-space' in html:
        passes.append("✅ Использует spacing токены")
    else:
        issues.append("❌ Нет spacing токенов")
    
    # 8. Тени (elevation)
    if '--md-elevation' in html:
        passes.append("✅ Использует elevation тени")
    else:
        issues.append("❌ Нет elevation теней")
    
    # 9. Скругления (shape)
    if '--md-shape' in html:
        passes.append("✅ Использует shape токены")
    else:
        issues.append("❌ Нет shape токенов")
    
    # 10. Анимации
    if '@keyframes' in html or 'animation' in html or 'transition' in html:
        passes.append("✅ Есть анимации/переходы")
    else:
        issues.append("❌ Нет анимаций")
    
    # 11. Форма
    if '<form' in html or 'type="text"' in html or 'type="tel"' in html or 'type="email"' in html:
        passes.append("✅ Есть форма с полями")
    else:
        issues.append("❌ Нет формы")
    
    # 12. Семантическая структура
    for tag in ['header', 'section', 'footer', 'nav']:
        if f'<{tag}' in html.lower():
            passes.append(f"✅ Есть семантический тег <{tag}>")
    
    print(f"\n{'='*50}")
    print(f"  CRITIC — ПРОВЕРКА КАЧЕСТВА")
    print(f"  Файл: {path}")
    print(f"{'='*50}\n")
    
    for p in passes:
        print(f"  {p}")
    
    print()
    
    if issues:
        for i in issues:
            print(f"  {i}")
        print(f"\n  ⚠️  Найдено {len(issues)} проблем")
        return False
    else:
        print(f"  ✅ Все проверки пройдены!")
        return True

if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else '/opt/data/ace-demo/index.html'
    result = check_file(path)
    sys.exit(0 if result else 1)
