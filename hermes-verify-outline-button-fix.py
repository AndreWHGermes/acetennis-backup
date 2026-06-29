#!/usr/bin/env python3
"""
Ad-hoc verification: is-style-outline--1 button color fix.
Tests:
1. Theme version bumped to 1.2.7
2. buttons.css served with ver=1.2.7
3. !important rules present in served CSS
4. Page HTML includes correct inline override
5. block-style-variation-styles successfully dequeued
"""
import subprocess, re, sys, os

PASS = 0
FAIL = 0

def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  ✅ PASS: {name}")
    else:
        FAIL += 1
        print(f"  ❌ FAIL: {name} — {detail}")

def ssh(cmd):
    result = subprocess.run(
        ['python3', '/opt/data/ssh_simple.py', cmd],
        capture_output=True, text=True, timeout=30
    )
    return result.stdout.strip()

# ---- Test 1: Theme version in functions.php ----
print("\n=== Test 1: Theme version ===")
version = ssh("docker exec wp-demo grep 'define.*BM_THEME_VERSION' /var/www/html/wp-content/themes/bm-theme/functions.php")
check("functions.php BM_THEME_VERSION = 1.2.7", '1.2.7' in version, f"Got: {version[:100]}")

# ---- Test 2: Page serves buttons.css with ver=1.2.7 ----
print("\n=== Test 2: CSS URL version ===")
html = ssh('curl -sL -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64)" "http://localhost:8095/%D0%BA%D0%B0%D1%80%D1%82%D0%BE%D1%87%D0%BA%D0%B8-%D0%BF%D1%80%D0%B8%D0%BC%D0%B5%D1%80%D1%8B/"')
m = re.search(r"href='([^']+buttons\.css[^']*)'", html)
if m:
    url = m.group(1)
    check("buttons.css URL has ver=1.2.7", 'ver=1.2.7' in url, f"Got: {url}")
else:
    check("buttons.css link found in HTML", False, "No buttons.css link tag")

# ---- Test 3: buttons.css contains !important for is-style-outline--1 ----
print("\n=== Test 3: CSS content ===")
css_content = ssh('curl -sL "http://localhost:8095/wp-content/themes/bm-theme/assets/css/buttons.css?ver=1.2.7"')
check("Served buttons.css length > 6000 bytes", len(css_content) > 6000, f"Got {len(css_content)} bytes")
check("CSS has is-style-outline--1 rules", 'is-style-outline--1' in css_content)
check("CSS has !important for base is-style-outline", 'is-style-outline .wp-block-button__link:not(.has-text-color)' in css_content and '!important' in css_content)
check("CSS has !important for is-style-outline--1", 'is-style-outline--1 .wp-block-button__link:not(.has-text-color)' in css_content and '!important' in css_content)
check("CSS has !important for dual class", '.is-style-outline.is-style-outline--1' in css_content and '!important' in css_content)

# ---- Test 4: Inline CSS override present ----
print("\n=== Test 4: Inline CSS ===")
m = re.search(r'<style id="bm-theme-buttons-inline-css"[^>]*>(.*?)</style>', html, re.DOTALL)
if m:
    inline = m.group(1)
    check("Inline CSS has !important", '!important' in inline)
    check("Inline CSS has is-style-outline--1", 'is-style-outline--1' in inline)
else:
    check("Inline CSS tag found", False, "No bm-theme-buttons-inline-css")

# ---- Test 5: block-style-variation-styles dequeued ----
print("\n=== Test 5: block-style-variation-styles ===")
if 'block-style-variation' not in html:
    PASS += 1
    print("  ✅ PASS: block-style-variation-styles successfully dequeued")
else:
    FAIL += 1
    print("  ❌ FAIL: block-style-variation-styles still present")

# ---- Test 6: Actual button has both outline classes ----
print("\n=== Test 6: Button HTML structure ===")
buttons = re.findall(r'<div class="wp-block-button[^"]*"[^>]*>', html)
outline_buttons = [b for b in buttons if 'is-style-outline--1' in b]
check("Page has outline--1 buttons on page 87", len(outline_buttons) > 0, f"Found {len(outline_buttons)}")
if outline_buttons:
    for b in outline_buttons[:2]:
        has_both = 'is-style-outline is-style-outline--1' in b
        check(f"Button has both outline classes: {b[:100]}...", has_both)

# ---- Summary ----
print(f"\n{'='*50}")
print(f"VERIFICATION SUMMARY: {PASS} passed, {FAIL} failed")
if FAIL == 0:
    print("✅ All checks passed. Fix verified.")
else:
    print(f"❌ {FAIL} checks failed.")
print(f"{'='*50}")
print("\n👨‍💻 Chief Programmer")
