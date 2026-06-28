#!/usr/bin/env python3
"""Ad-hoc verification: is-style-outline--1 button color fix on BM Theme."""
import os, sys, re, subprocess

HOST = "91.132.57.16"
SSH_KEY = os.path.expanduser("~/.ssh/id_ed25519")

results = {"passed": 0, "failed": 0, "checks": []}

def check(name, ok, detail=""):
    results["checks"].append({"name": name, "ok": ok, "detail": detail})
    if ok:
        results["passed"] += 1
        print(f"  OK {name}")
    else:
        results["failed"] += 1
        print(f"  FAIL {name}: {detail}")

def ssh(cmd):
    full = f'ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -i {SSH_KEY} root@{HOST} {cmd}'
    r = subprocess.run(full, shell=True, capture_output=True, text=True, timeout=20)
    return r.stdout.strip(), r.stderr.strip(), r.returncode

def docker_curl(path):
    """Curl a URL path on the WordPress container via remote SSH."""
    url = f"http://localhost:8095{path}"
    full = f'ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -i {SSH_KEY} root@{HOST} curl -sL --connect-timeout 10 --max-time 15 "{url}"'
    r = subprocess.run(full, shell=True, capture_output=True, text=True, timeout=25)
    return r.stdout, r.returncode

print("=== Ad-hoc verification: is-style-outline--1 button color fix ===\n")

# 1. Theme version bumped
stdout, _, rc = ssh('docker exec wp-demo grep "BM_THEME_VERSION" /var/www/html/wp-content/themes/bm-theme/functions.php')
ver = re.search(r'"BM_THEME_VERSION",\s*"([\d.]+)"', stdout)
current_ver = ver.group(1) if ver else "unknown"
check("Theme version bumped", current_ver >= "1.2.3" if current_ver != "unknown" else False,
      f"version={current_ver}, expected >= 1.2.3")

# 2. Dual-class selector in buttons.css
stdout, _, rc = ssh('docker exec wp-demo grep -c "is-style-outline.is-style-outline--1" /var/www/html/wp-content/themes/bm-theme/assets/css/buttons.css')
count = int(stdout) if stdout.strip().isdigit() else 0
check("Dual-class selector in buttons.css", count >= 5, f"found {count} occurrences, expected >=5")

# 3. buttons.css file size
stdout, _, rc = ssh('docker exec wp-demo wc -c /var/www/html/wp-content/themes/bm-theme/assets/css/buttons.css')
size = int(stdout.split()[0]) if stdout.strip() else 0
check("buttons.css file size reasonable", size > 6000, f"size={size} bytes, expected >6000")

# 4. Page loads with ver=1.2.3
html, rc = docker_curl("/test-button/")
ver_in_page = "ver=1.2.3" in html
check("Page loads with ver=1.2.3", ver_in_page,
      "found" if ver_in_page else "NOT found")

# 5. Button has both outline classes
has_dual_class = 'is-style-outline is-style-outline--1' in html
check("Button has both classes", has_dual_class,
      "found" if has_dual_class else "NOT found")

# 6. CSS file serves dual-class selector
css_content, rc = docker_curl("/wp-content/themes/bm-theme/assets/css/buttons.css?ver=1.2.3")
has_dual_in_css = "is-style-outline.is-style-outline--1" in css_content
check("CSS serves dual-class selector", has_dual_in_css,
      "found" if has_dual_in_css else "NOT found")

# 7. CSS has !important
has_imp = "!important" in css_content
check("CSS has !important", has_imp, "found" if has_imp else "NOT found")

# 8. No currentColor for --1 in theme CSS
bad = re.search(r'is-style-outline--1[^}]*currentColor', css_content)
check("No currentColor for --1 in theme CSS", not bad,
      "currentColor found for --1!" if bad else "clean")

# 9. Other pages load
for pid in [151, 111, 87]:
    html2, rc2 = docker_curl(f"/?p={pid}")
    check(f"Page {pid} loads (no 500)", rc2 == 0 and len(html2) > 1000,
          f"status={rc2}, len={len(html2)}")

# 10. Backup exists
stdout, _, rc = ssh('docker exec wp-demo sh -c "test -f /var/www/html/wp-content/themes/bm-theme/assets/css/buttons.css.bak && echo OK || echo NO"')
check("Backup .bak file exists", stdout.strip() == "OK",
      "present" if stdout.strip() == "OK" else "missing")

print(f"\n=== Result: {results['passed']}/{results['passed']+results['failed']} passed ===")
sys.exit(1 if results['failed'] > 0 else 0)
