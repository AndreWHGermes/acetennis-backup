import re

path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css'
with open(path, 'r') as f:
    content = f.read()

# Remove the Python script junk that got appended
# Find the pattern: }with open(... and everything up to the last CSS block
# The junk starts after "}with open" until the last (clean) /* Равная высота */
# Strategy: keep everything up to and including line 333 (the Section 6 comment),
# then keep only the last occurrence of our CSS fix

lines = content.splitlines()

# Find the last occurrence of our clean CSS block
clean_block_start = None
for i, line in enumerate(lines):
    if '/* Равная высота скролл-блоков на мобильном */' in line:
        clean_block_start = i

if clean_block_start is not None:
    # Keep everything up to line 332 (the end of original content)
    # Then the last clean CSS block
    result = '\n'.join(lines[:333]) + '\n' + '\n'.join(lines[clean_block_start:])
    with open(path, 'w') as f:
        f.write(result)
    print(f"Fixed. Lines before: {len(lines)}, after: {len(result.splitlines())}")
    print(f"Clean block starts at line {clean_block_start + 1} (1-indexed)")
else:
    print("Could not find clean CSS block")
