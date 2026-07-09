import re, subprocess

with open('/opt/data/builder/editor.html', 'r') as f:
    content = f.read()

# Find the duplicated block (with indentation, inside init)
# Starts with:                     // Canvas drop zone
# Ends with:   canvas.addEventListener('dragend'
# Remove everything between these two markers

start_marker = "                    // Canvas drop zone — делегирование событий на canvas-frame"
end_marker = "canvas.addEventListener('dragend'"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker, start_idx + 1)

if start_idx >= 0 and end_idx >= 0:
    print(f"Removing duplicated block from {start_idx} to {end_idx}")
    # Go back to the beginning of this block (find the line start)
    while start_idx > 0 and content[start_idx-1] != '\n':
        start_idx -= 1
    
    content = content[:start_idx] + content[end_idx:]
    print(f"Removed, new size: {len(content)}")
else:
    print(f"Markers: start={start_idx}, end={end_idx}")
    if start_idx >= 0:
        print(f"Start context: {repr(content[start_idx:start_idx+200])}")

with open('/opt/data/builder/editor.html', 'w') as f:
    f.write(content)

# Check syntax
m = re.search(r'<script>(.*?)</script>', content, re.DOTALL)
if m:
    with open('/opt/data/builder/fix_check.js', 'w') as f:
        f.write(m.group(1))
    r = subprocess.run(['node', '--check', '/opt/data/builder/fix_check.js'], capture_output=True, text=True)
    print(f'Syntax: {"OK" if r.returncode == 0 else r.stderr[:300]}')
