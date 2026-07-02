#!/usr/bin/env python3
"""Transform section content for proper GrapesJS editor compatibility."""

import json, re, sys

with open('/tmp/sections-backup.json') as f:
    sections = json.load(f)

def clean_html(html):
    # Remove empty style attrs
    html = re.sub(r'\s+style=""', '', html)
    html = re.sub(r'\s+style="\s*"', '', html)
    
    # Normalize whitespace
    html = re.sub(r'>\s+<', '>\n<', html)
    
    # Remove simple margin-top:NNpx that editor handles via section-block
    html = re.sub(r'\s+style="margin-top:\s*10px;?\s*"', '', html)
    html = re.sub(r'\s+style="margin-bottom:\s*10px;?\s*"', '', html)
    html = re.sub(r'\s+style="margin-top:\s*8px;?\s*"', '', html)
    html = re.sub(r'\s+style="margin-top:\s*6px;?\s*"', '', html)
    html = re.sub(r'\s+style="margin-top:\s*12px;?\s*"', '', html)
    
    # Clean styles that have ONLY spacing props
    def clean_style(m):
        full = m.group(1)
        visual = ['color:', 'font-size', 'font-weight', 'background', 'border',
                  'display:', 'flex:', 'gap:', 'justify-content', 'align-items',
                  'width:', 'height:', 'border-radius', 'line-height', 'text-decoration']
        if any(v in full for v in visual):
            parts = full.split(';')
            clean = []
            for p in parts:
                p = p.strip()
                if p and not re.match(r'^\s*(margin-top|margin-bottom):', p):
                    clean.append(p)
            if clean:
                return ' style="' + '; '.join(clean) + '"'
            return ''
        return ''
    
    html = re.sub(r'\s+style="([^"]*)"', clean_style, html)
    return html.strip()

def process_section(s):
    if s.get('html'):
        s['html'] = clean_html(s['html'])
    return s

processed = [process_section(s) for s in sections]

with open('/tmp/sections-transformed.json', 'w', encoding='utf-8') as f:
    json.dump(processed, f, ensure_ascii=False, indent=2)

print(f"Processed {len(processed)} sections")
for b, a in zip(sections, processed):
    if b['html'] != a['html']:
        print(f"  CHANGED {b['id']} ({b.get('title','?')}): {len(b['html'])}→{len(a['html'])} chars")
    else:
        print(f"  UNCHANGED {b['id']} ({b.get('title','?')})")
