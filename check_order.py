#!/usr/bin/env python3
"""Check the order of CSS stylesheets on the page."""
import sys, re, html

content = sys.stdin.read()

# Extract all style/link tags
pattern = r'<(?:link[^>]*stylesheet[^>]*|style[^>]*>)'
matches = re.findall(pattern, content)

for i, m in enumerate(matches):
    # Get href or id
    href = re.search(r'href="([^"]*)"', m)
    sid = re.search(r'id="([^"]*)"', m)
    label = href.group(1) if href else (sid.group(1) if sid else "unknown")
    # Truncate long URLs
    if len(label) > 80:
        label = label[-80:]
    print(f"{i:3d}. {label}")
