#!/opt/data/venv/bin/python3
"""Full verification: outline button fix status."""
import pexpect, re, sys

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
    return (child.before or "").strip()

PASS = 0
FAIL = 0
def check(name, ok, detail=""):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"  ✅ PASS: {name}")
    else:
        FAIL += 1
        print(f"  ❌ FAIL: {name} — {detail}")

# 1. Theme version
print("=== Test 1: Theme version ===")
functions = ssh_cmd('docker exec wp-demo grep "define.*BM_THEME_VERSION" /var/www/html/wp-content/themes/bm-theme/functions.php')
check("BM_THEME_VERSION = 1.2.7", '1.2.7' in functions, f"Got: {functions[:100]}")

# 2. Fetch the page
page_url = 'http://localhost:8095/%D0%BA%D0%B0%D1%80%D1%82%D0%BE%D1%87%D0%BA%D0%B8-%D0%BF%D1%80%D0%B8%D0%BC%D0%B5%D1%80%D1%8B/'
html = ssh_cmd(f'curl -sL -H "User-Agent: Mozilla/5.0" "{page_url}" 2>/dev/null')
print(f"\n=== Page loaded: {len(html)} bytes ===")

# 3. CSS URL version
m = re.search(r"href='([^']*buttons\.css[^']*)'", html)
if m:
    url = m.group(1)
    check("buttons.css URL found", True)
    check("Version 1.2.7 in URL", 'ver=1.2.7' in url, f"Got: {url}")
else:
    check("buttons.css URL found", False, "No buttons.css link in HTML")

# 4. Inline CSS
m = re.search(r'<style id="bm-theme-buttons-inline-css"[^>]*>(.*?)</style>', html, re.DOTALL)
if m:
    check("Inline CSS tag found", True)
    css = m.group(1)
    check("Inline CSS has !important", '!important' in css)
    check("Inline CSS has is-style-outline--1", 'is-style-outline--1' in css)
    check("Inline CSS has .is-style-outline.is-style-outline--1", '.is-style-outline.is-style-outline--1' in css)
else:
    check("Inline CSS tag found", False, "No bm-theme-buttons-inline-css")

# 5. block-style-variation-styles dequeued
check("block-style-variation-styles dequeued", 'block-style-variation-styles' not in html)

# 6. Button classes on page
buttons = re.findall(r'<div class="wp-block-button[^"]*"[^>]*>', html)
outline_buttons = [b for b in buttons if 'is-style-outline--1' in b]
check(f"Page has outline--1 buttons", len(outline_buttons) > 0, f"Found {len(outline_buttons)}")
has_dual = any('is-style-outline is-style-outline--1' in b for b in buttons)
check("Buttons have dual classes", has_dual)

# 7. Check the actual buttons.css served content
css_content = ssh_cmd('curl -sL "http://localhost:8095/wp-content/themes/bm-theme/assets/css/buttons.css?ver=1.2.7" 2>/dev/null')
check(f"buttons.css served ({len(css_content)} bytes)", len(css_content) > 6000, f"Got {len(css_content)} bytes")
check("Has is-style-outline--1 rules", 'is-style-outline--1' in css_content)
check("Has !important", '!important' in css_content)
check("Has dual class selector", '.is-style-outline.is-style-outline--1' in css_content)

# 8. Check WP core :where() style - should be present but overridden
check("WP core :where(currentColor) found", 'currentColor' in html)

print(f"\n{'='*50}")
print(f"VERIFICATION SUMMARY: {PASS} passed, {FAIL} failed")
if FAIL == 0:
    print("✅ Fix verified and working on remote server")
else:
    print(f"❌ {FAIL} checks failed")
print(f"{'='*50}")
print("\n👨‍💻 Chief Programmer")
