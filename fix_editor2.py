import re, subprocess

with open('/opt/data/builder/editor.html', 'r') as f:
    content = f.read()

# Find the duplicated section
# The first (correct) palette handler ends with:
#             });
# 
#             // Canvas drop zone
# Then the duplicated code starts with extra indentation

# Remove the duplicated inner block
# Pattern: the inner duplicated code after the first canvas declaration
old_dup = """            // Canvas drop zone
            const canvas = document.getElementById('canvas-frame');
            let dragCounter = 0;
                        item.addEventListener('dragstart', (e) => {
                            e.dataTransfer.setData('text/plain', 'palette:' + item.dataset.type);
                            e.dataTransfer.effectAllowed = 'copy';
                            editor._dragData = 'palette:' + item.dataset.type;
                        });
                    });"""

new_good = """            // Canvas drop zone
            const canvas = document.getElementById('canvas-frame');
            let dragCounter = 0;"""

if old_dup in content:
    content = content.replace(old_dup, new_good)
    print("Removed duplication!")
else:
    print("Pattern not found")
    # Show what's after the first Canvas drop zone
    idx = content.find("Canvas drop zone")
    if idx >= 0:
        print(content[idx:idx+400])

with open('/opt/data/builder/editor.html', 'w') as f:
    f.write(content)

# Check syntax
m = re.search(r'<script>(.*?)</script>', content, re.DOTALL)
if m:
    with open('/opt/data/builder/fix_check.js', 'w') as f:
        f.write(m.group(1))
    r = subprocess.run(['node', '--check', '/opt/data/builder/fix_check.js'], capture_output=True, text=True)
    print(f'Syntax: {"OK" if r.returncode == 0 else r.stderr[:300]}')
