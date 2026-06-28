#!/usr/bin/env python3
"""Extract the actual rendered button HTML and surrounding context."""
import sys, re, html

content = sys.stdin.read()

# Find the test button in the content
idx = content.find('Тестовая кнопка')
if idx >= 0:
    start = max(0, idx - 500)
    end = min(len(content), idx + 200)
    section = content[start:end]
    print("=== Button HTML context ===")
    print(section)
else:
    print("Button text not found!")

# Also find wp-custom-css content
style_match = re.search(r'<style id="wp-custom-css">(.*?)</style>', content, re.DOTALL)
if style_match:
    decoded = html.unescape(style_match.group(1))
    print("\n=== wp-custom-css ===")
    print(decoded)
