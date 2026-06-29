#!/usr/bin/env python3
import subprocess, re

# Fetch the page
result = subprocess.run(['python3', '/opt/data/ssh_simple.py',
    'curl -sL -H "User-Agent: Mozilla/5.0" "http://localhost:8095/%D0%BA%D0%B0%D1%80%D1%82%D0%BE%D1%87%D0%BA%D0%B8-%D0%BF%D1%80%D0%B8%D0%BC%D0%B5%D1%80%D1%8B/"'],
    capture_output=True, text=True, timeout=30)
html = result.stdout

# Extract buttons.css URL
m = re.search(r"href='([^']+buttons\.css[^']*)'", html)
if m:
    buttons_url = m.group(1)
    print('Buttons CSS URL:', buttons_url)

    # Fetch the CSS file
    css_result = subprocess.run(['python3', '/opt/data/ssh_simple.py',
        f'curl -sL "{buttons_url}"'],
        capture_output=True, text=True, timeout=15)
    css = css_result.stdout
    print('\\nButtons CSS length:', len(css))

    # Check for outline rules
    outline_lines = [l for l in css.split('\n') if 'outline' in l.lower() or 'currentColor' in l]
    for line in outline_lines[:20]:
        print('  ', line.strip()[:200])
    
    # Specifically check for is-style-outline--1 in the CSS
    if 'is-style-outline--1' in css:
        print('\\n✅ is-style-outline--1 rules FOUND in served CSS')
else:
    print('Buttons CSS URL NOT FOUND in HTML')
    # Debug: print all link tags with buttons in them
    for m in re.finditer(r"<link[^>]*buttons[^>]*>", html):
        print('Link tag:', m.group(0)[:300])
