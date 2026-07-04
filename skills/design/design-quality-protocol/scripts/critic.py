#!/usr/bin/env python3
"""Critic — проверка качества HTML-страницы на соответствие Material 3 стандартам.

Запуск: python3 scripts/critic.py /path/to/index.html
Проверяет HTML на соответствие протоколу качества Бизнес-Машины.

Коды возврата: 0 = все проверки пройдены, 1 = есть проблемы.
"""
import re, sys, os

CHECKS = {
    'design_tokens':      ('✅ design-tokens.css подключён',     '❌ design-tokens.css не подключён'),
    'md_tokens':          ('✅ Использует Material 3 токены',     '❌ Мало Material 3 токенов'),
    'no_hardcoded_colors':('✅ Нет хардкоженных цветов',          '❌ Хардкоженные цвета'),
    'font_inter':         ('✅ Подключён Inter',                  '❌ Inter не подключён'),
    'hover_effects':      ('✅ Есть hover-эффекты',               '❌ Нет hover-эффектов'),
    'typography_tokens':  ('✅ Использует типографические токены', '❌ Нет типографических токенов'),
    'spacing_tokens':     ('✅ Использует spacing токены',        '❌ Нет spacing токенов'),
    'elevation_tokens':   ('✅ Использует elevation тени',        '❌ Нет elevation теней'),
    'shape_tokens':       ('✅ Использует shape токены',          '❌ Нет shape токенов'),
    'animations':         ('✅ Есть анимации/переходы',           '❌ Нет анимаций'),
    'form_present':       ('✅ Есть форма с полями',              '❌ Нет формы'),
    'semantic_tags':      ('✅ Есть семантические теги',          '❌ Нет семантических тегов'),
}

EXEMPT_COLORS = [
    '#65b730', '#1d3454', '#2563eb', '#dc2626', '#ffffff', '#000000',
    '#f5f7fa', '#f2f5f0', '#e2e8f0', '#94a3b8',
    '#3A4F6E', '#4D6589', '#6B83A3', '#E9EDF3', '#F0F3F8',
    '#82B343', '#9CC85E', '#B8DB80', '#D4E9B0', '#E8F3D6', '#6A9635',
    '#1A202C', '#4A5568',
]

def check_file(path):
    if not os.path.exists(path):
        print(f"  ❌ Файл не найден: {path}")
        return False

    with open(path) as f:
        html = f.read()

    issues, passes = [], []

    # 1. design-tokens.css linked
    if 'design-tokens.css' in html:
        passes.append(CHECKS['design_tokens'][0])
    else:
        issues.append(CHECKS['design_tokens'][1])

    # 2. Material 3 tokens used
    md_vars = set(re.findall(r'var\(--md-[a-z0-9-]+\)', html))
    if len(md_vars) >= 5:
        passes.append(f"{CHECKS['md_tokens'][0]} ({len(md_vars)} уникальных)")
    else:
        issues.append(f"{CHECKS['md_tokens'][1]} ({len(md_vars)} найдено)")

    # 3. No hardcoded colors (except exempt)
    hc = re.findall(r'#[0-9a-fA-F]{6}', html)
    actual_hc = [c for c in hc if c.upper() not in [x.upper() for x in EXEMPT_COLORS]]
    if actual_hc:
        issues.append(f"{CHECKS['no_hardcoded_colors'][1]}: {', '.join(set(actual_hc))}")
    else:
        passes.append(CHECKS['no_hardcoded_colors'][0])

    # 4. Inter font
    if 'Inter' in html or "Inter" in html:
        passes.append(CHECKS['font_inter'][0])
    else:
        issues.append(CHECKS['font_inter'][1])

    # 5. Hover effects
    if ':hover' in html:
        passes.append(CHECKS['hover_effects'][0])
    else:
        issues.append(CHECKS['hover_effects'][1])

    # 6. Typography tokens
    if '--md-display' in html or '--md-headline' in html:
        passes.append(CHECKS['typography_tokens'][0])
    else:
        issues.append(CHECKS['typography_tokens'][1])

    # 7. Spacing tokens
    if '--md-space' in html:
        passes.append(CHECKS['spacing_tokens'][0])
    else:
        issues.append(CHECKS['spacing_tokens'][1])

    # 8. Elevation shadows
    if '--md-elevation' in html:
        passes.append(CHECKS['elevation_tokens'][0])
    else:
        issues.append(CHECKS['elevation_tokens'][1])

    # 9. Shape tokens
    if '--md-shape' in html:
        passes.append(CHECKS['shape_tokens'][0])
    else:
        issues.append(CHECKS['shape_tokens'][1])

    # 10. Animations
    if '@keyframes' in html or 'animation' in html or 'transition' in html:
        passes.append(CHECKS['animations'][0])
    else:
        issues.append(CHECKS['animations'][1])

    # 11. Form
    if '<form' in html or 'type="text"' in html or 'type="tel"' in html:
        passes.append(CHECKS['form_present'][0])
    else:
        issues.append(CHECKS['form_present'][1])

    # 12. Semantic structure
    tags_found = []
    for tag in ['header', 'section', 'footer', 'nav']:
        if f'<{tag}' in html.lower():
            tags_found.append(tag)
    if tags_found:
        passes.append(f"{CHECKS['semantic_tags'][0]}: <{'>, <'.join(tags_found)}>")
    else:
        issues.append(CHECKS['semantic_tags'][1])

    # Print results
    print(f"\n{'='*50}")
    print(f"  CRITIC — ПРОВЕРКА КАЧЕСТВА")
    print(f"  Файл: {os.path.basename(path)}")
    print(f"{'='*50}\n")
    for p in passes:
        print(f"  {p}")
    print()

    if issues:
        for i in issues:
            print(f"  {i}")
        print(f"\n  ⚠️  Найдено {len(issues)} проблем(ы).")
        return False

    print(f"  ✅ Все {len(passes)} проверок пройдено!")
    return True


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
    sys.exit(0 if check_file(path) else 1)
