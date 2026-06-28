#!/usr/bin/env python3
"""Extract full global-styles-inline-css content."""
import sys, re, html

content = sys.stdin.read()

styles = re.findall(r'<style id="global-styles-inline-css">(.*?)</style>', content, re.DOTALL)
if styles:
    decoded = html.unescape(styles[0])
    # Find all outline-related rules
    parts = decoded.split('}')
    for p in parts:
        if 'outline' in p.lower() or 'button' in p.lower():
            print(p.strip() + '}')
else:
    print("global-styles-inline-css not found")
