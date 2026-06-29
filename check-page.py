#!/opt/data/venv/bin/python3
"""SSH + check the page for inline CSS and button classes."""
import pexpect
import re

HOST = "91.132.57.16"
PASSW = "@ceTenn1s"
USER = "root"

def ssh_cmd(command):
    child = pexpect.spawn(
        f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 {USER}@{HOST} '{command}'",
        encoding='utf-8', timeout=30
    )
    i = child.expect(['password:', pexpect.TIMEOUT], timeout=10)
    if i == 0:
        child.sendline(PASSW)
    child.expect(pexpect.EOF, timeout=30)
    output = child.before.strip() if child.before else ""
    return output

# Fetch the page
page_url = 'http://localhost:8095/%D0%BA%D0%B0%D1%80%D1%82%D0%BE%D1%87%D0%BA%D0%B8-%D0%BF%D1%80%D0%B8%D0%BC%D0%B5%D1%80%D1%8B/'
cmd = f'curl -sL -H "User-Agent: Mozilla/5.0" "{page_url}" 2>/dev/null'
html = ssh_cmd(cmd)

print(f"Page HTML length: {len(html)} bytes")
print()

# Check for inline CSS
m = re.search(r'<style id="bm-theme-buttons-inline-css"[^>]*>(.*?)</style>', html, re.DOTALL)
if m:
    inline_css = m.group(1)
    print(f"Inline CSS found: {len(inline_css)} bytes")
    print(f"Has !important: {'!important' in inline_css}")
    print(f"Has is-style-outline--1: {'is-style-outline--1' in inline_css}")
    print(f"First 200 chars: {inline_css[:200]}")
else:
    print("NO inline CSS found!")

print()

# Check button classes
button_blocks = re.findall(r'<div class="wp-block-button[^"]*"[^>]*>', html)
print(f"Button blocks found: {len(button_blocks)}")
for bb in button_blocks[:5]:
    has_outline = 'is-style-outline' in bb
    has_outline_1 = 'is-style-outline--1' in bb
    print(f"  class={bb[:120]} outline={has_outline} outline_1={has_outline_1}")

# Check block-style-variation-styles
if 'block-style-variation-styles' in html:
    print("\nblock-style-variation-styles still PRESENT")
else:
    print("\nblock-style-variation-styles successfully DEQUEUED")

print("\n👨‍💻 Chief Programmer")
