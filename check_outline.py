#!/usr/bin/env python3
import subprocess, re, sys

# Fetch the test page
cmd = 'curl -sL "http://localhost:8095/test-outline-only/"'
result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
html = result.stdout

# Find all is-style-outline references
classes = re.findall(r'is-style-outline[^" >]*', html)
print("Classes found:", classes)

# Find button blocks
button_blocks = re.findall(r'<div class="wp-block-button[^>]*">', html)
for bb in button_blocks:
    print("Button block:", bb[:150])

# Find button links
buttons = re.findall(r'<a[^>]*class="[^"]*wp-block-button__link[^"]*"[^>]*>', html)
for b in buttons:
    print("Button link:", b[:200])
