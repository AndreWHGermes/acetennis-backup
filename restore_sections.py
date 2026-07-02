#!/usr/bin/env python3
import re, json, html

with open('/opt/data/output.html', 'r') as f:
    content = f.read()

sections = []
# Split by fullscreen-overlay
pattern = r'<div class="fullscreen-overlay" id="([^"]+)"'

parts = re.split(pattern, content)
# parts[0] is before first overlay
# parts[1] is id, parts[2] is content from that overlay to next
# ... alternating

i = 1
idx = 0
while i < len(parts):
    section_id = parts[i]
    body = parts[i+1]
    
    # Find title
    title_match = re.search(r'fullscreen-bar-title">(.*?)</span>', body)
    title = html.unescape(re.sub(r'<[^>]+>', '', title_match.group(1))).strip() if title_match else section_id
    
    # Find content - after fullscreen-content"> and before last </div></div> closing
    ci = body.find('fullscreen-content">')
    if ci >= 0:
        ci += len('fullscreen-content">')
        # Find the last </div></div> in body (closes content + overlay)
        di = body.rfind('</div></div>')
        if di >= ci:
            section_html = body[ci:di].strip()
        else:
            section_html = body[ci:].strip()
    else:
        section_html = ''
    
    if idx < 9:
        cat = 'main'
    elif idx < 11:
        cat = 'promo'
    else:
        cat = 'info'
    
    sections.append({
        "id": section_id,
        "title": title,
        "category": cat,
        "order": idx,
        "icon": "file-text",
        "menuLabel": "",
        "menuDesc": "",
        "html": section_html,
        "css": ""
    })
    
    i += 2
    idx += 1

with open('/opt/data/sections.json', 'w', encoding='utf-8') as f:
    json.dump(sections, f, ensure_ascii=False, indent=4)

print(f"Extracted {len(sections)} sections:")
for s in sections:
    print(f"  {s['id']}: {s['title']} - {len(s['html'])} chars")
