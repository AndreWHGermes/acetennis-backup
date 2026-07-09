import re, subprocess

with open('/opt/data/builder/editor.html', 'r') as f:
    content = f.read()

# The exact bytes around the problem area
import re

# Find cmdUpdate and see what's after it
idx = content.find("cmdUpdate(uuid, props)")
snippet = content[idx:idx+150]
print("Before fix:")
print(repr(snippet))

# Fix: add }, after the return
old_lines = "cmdUpdate(uuid, props) {\n            return new UpdateCommand(uuid, props);\n\n\n // === Navigator ==="
new_lines = "cmdUpdate(uuid, props) {\n            return new UpdateCommand(uuid, props);\n        },\n\n        // === Navigator ==="

if old_lines in content:
    content = content.replace(old_lines, new_lines)
    with open('/opt/data/builder/editor.html', 'w') as f:
        f.write(content)
    print("Fixed!")
else:
    print("Pattern not found")
    # Try with different number of newlines
    for n in range(0, 5):
        old_test = "cmdUpdate(uuid, props) {\n            return new UpdateCommand(uuid, props);" + "\n" * n + " // === Navigator ==="
        if old_test in content:
            print(f"Found with {n} newlines!")
            break

# Verify syntax
with open('/opt/data/builder/editor.html', 'r') as f:
    c2 = f.read()
m = re.search(r'<script>(.*?)</script>', c2, re.DOTALL)
if m:
    with open('/opt/data/builder/fix_check.js', 'w') as f:
        f.write(m.group(1))
    r = subprocess.run(['node', '--check', '/opt/data/builder/fix_check.js'], capture_output=True, text=True)
    print(f'Syntax: {"OK" if r.returncode == 0 else r.stderr[:200]}')
