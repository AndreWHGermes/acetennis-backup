#!/usr/bin/env python3
"""Check all CSS rules for is-style-outline--1 and currentColor in a WordPress page."""
import sys, re, html

content = sys.stdin.read()

# Print all style blocks that mention button/outline
styles = re.findall(r'<style[^>]*>(.*?)</style>', content, re.DOTALL)
for s in styles:
    decoded = html.unescape(s)
    if 'outline' in decoded.lower():
        # Get the style id
        sid_match = re.search(r'id=(["\'])(.*?)\1', 
            content[content.index(s)-200:content.index(s)] if s in content else '')
        sid = sid_match.group(2) if sid_match else 'unknown'
        print(f"\n=== STYLE: {sid} ===")
        print(decoded[:300])
