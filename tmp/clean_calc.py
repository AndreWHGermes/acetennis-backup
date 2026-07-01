import re

path = '/opt/data/cache/wp-deploy/themes/themes/gbm-template/css/tokens.css'
with open(path, 'r') as f:
    content = f.read()

# Replace calc(1px * N) -> Npx
def replace_calc(m):
    inner = m.group(1)
    parts = inner.split('*')
    if len(parts) == 2:
        a = parts[0].strip()
        b = parts[1].strip()
        if a == '1px':
            return b
        elif b == '1px':
            return a
    return m.group(0)

content = re.sub(r'calc\((\d+px\s*\*\s*\d+|\d+\s*\*\s*\d+px)\)', replace_calc, content)

with open(path, 'w') as f:
    f.write(content)

# Check remaining calc
remaining = re.findall(r'calc\([^)]+\)', content)
print(f'Remaining calc(): {len(remaining)}')
for c in remaining:
    print(f'  {c}')
