import re

path = '/opt/data/cache/wp-deploy/themes/themes/gbm-template/css/tokens.css'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Remove BOM if present
if content.startswith('\ufeff'):
    content = content[1:]
    print("BOM removed")

# Define calc replacements (from -> to)
repl = {
    'calc(var(--space-step) * 20)': '40px',
    'calc(var(--space-step) * 36)': '72px',
    'calc(var(--space-step) * 28)': '56px',
    'calc(var(--space-step) * 450)': '900px',
    'calc(var(--space-step) * 160)': '320px',
    'calc(var(--space-step) * 16)': '32px',
    'calc(var(--space-step) * 14)': '28px',
    'calc(var(--space-step) * 13)': '26px',
    'calc(var(--space-step) * 12)': '24px',
    'calc(var(--space-step) * 11)': '22px',
    'calc(var(--space-step) * 10)': '20px',
    'calc(var(--space-step) * 9)': '18px',
    'calc(var(--space-step) * 8)': '16px',
    'calc(var(--space-step) * 7)': '14px',
    'calc(var(--space-step) * 6)': '12px',
    'calc(var(--space-step) * 5)': '10px',
    'calc(var(--space-step) * 4)': '8px',
    'calc(var(--space-step) * 3)': '6px',
    'calc(var(--space-step) * 130)': '260px',
    'calc(var(--space-step) * 110)': '220px',
    'calc(var(--space-step) * 55)': '110px',
    'calc(var(--space-step) * 85)': '170px',
    'calc(var(--space-step) * 4.25)': '8.5px',
    'calc(var(--space-step) * 23)': '46px',
    # font-step
    'calc(var(--font-step) * 28)': '28px',
    'calc(var(--font-step) * 16)': '16px',
    'calc(var(--font-step) * 14)': '14px',
    'calc(var(--font-step) * 13)': '13px',
    'calc(var(--font-step) * 12)': '12px',
    'calc(var(--font-step) * 10)': '10px',
    # radius-step
    'calc(var(--radius-step) * 14)': '28px',
    'var(--radius-step)': '2px',
    # scale-1px direct usage
    'var(--scale-1px)': '1px',
    # scale calc
    'calc(var(--scale-1px) * 8)': '8px',
    'calc(var(--scale-1px) * 7)': '7px',
    'calc(var(--scale-1px) * 5)': '5px',
    'calc(var(--scale-1px) * 3)': '3px',
    'calc(var(--scale-1px) * 2)': '2px',
}

for old, new in repl.items():
    count = content.count(old)
    if count > 0:
        content = content.replace(old, new)
        print(f'  {old:>50} -> {new:<10} ({count}x)')
    else:
        print(f'  {old:>50} -> SKIP (not found)')

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'\nTotal: {len(content)} chars written')
