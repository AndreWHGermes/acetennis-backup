#!/usr/bin/env python3
"""Ad-hoc verification: slider removal + CSS offset changes on wp-demo."""
import subprocess, sys, re, os, json

SSH_KEY = os.path.expanduser("~/.ssh/id_rsa")
SSH_OPTS = ["-i", SSH_KEY, "-o", "StrictHostKeyChecking=no"]
HOST = "root@91.132.57.16"

def ssh_run(cmd):
    r = subprocess.run(
        ["ssh"] + SSH_OPTS + [HOST, cmd],
        capture_output=True, text=True, timeout=15
    )
    return r.stdout.strip() + r.stderr.strip()

results = []

def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    results.append((status, name, detail))
    sym = "✅" if ok else "❌"
    print(f"  {sym} {status} | {name}")
    if detail:
        print(f"         └─ {detail}")

# 1. Post content
print("1. post_content checks...")
out = ssh_run(
    "docker exec wp-demo wp post get 159 --field=content --allow-root 2>/dev/null"
)
content = re.sub(r'^\[.*?\] PHP Warning:.*?\n', '', out, flags=re.MULTILINE).strip()
check("gbm-slider-free removed", 'gbm-slider-free' not in content,
      f"found: {'gbm-slider-free' in content}")
check("gbm-slider present", 'gbm-slider swiper' in content)
check("gbm-slider-2 present", 'gbm-slider-2 swiper' in content)
check("gbm-slider-3 absent", 'gbm-slider-3' not in content)
check("gbm-slider-mob absent", 'gbm-slider-mob' not in content)
check("Post not empty", len(content) > 100,
      f"length: {len(content)} chars")

# 2. CSS ::after rule
print("\n2. CSS ::after rule checks...")
out2 = ssh_run(
    "docker exec wp-demo grep -c 'swiper-wrapper::after' "
    "/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css"
)
after_count = int(out2.strip() or "0")
check("4 ::after selectors (slider, -2, -3, -mob)",
      after_count == 4, f"found {after_count}")

out3 = ssh_run(
    "docker exec wp-demo grep 'swiper-wrapper::after' "
    "/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css"
)
check("No gbm-slider-free in ::after rule",
      'gbm-slider-free' not in out3)

out4 = ssh_run(
    "docker exec wp-demo grep -B1 'swiper-wrapper::after' "
    "/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css"
)
check("::after only inside @media (max-width)",
      'max-width: 781px' in out4)

# 3. HTTP page
print("\n3. HTTP page checks...")
import urllib.request
url = "http://91.132.57.16:8095/%D1%82%D0%B5%D1%81%D1%82-cover-%D1%81%D0%BB%D0%B0%D0%B9%D0%B4%D0%B5%D1%80/"
req = urllib.request.Request(url)
with urllib.request.urlopen(req, timeout=10) as resp:
    html = resp.read().decode('utf-8')
    status = resp.status
check("HTTP 200", status == 200, f"HTTP {status}")
check("No free-slider in rendered HTML",
      'gbm-slider-free' not in html and 'Free-слайдер' not in html)
check("First slider with slides visible",
      'gbm-slider swiper' in html and 'Слайд 1' in html)
check("Second slider with slides visible",
      'gbm-slider-2 swiper' in html and 'Услуга 1' in html)
check("Content after covers present",
      'После Cover' in html)

# 4. Backup checks
print("\n4. Backup checks...")
out5 = ssh_run(
    "docker exec wp-demo ls -la "
    "/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css.bak 2>/dev/null"
)
check("frontend.css.bak exists", out5.strip() != "")

out6 = ssh_run(
    "docker exec wp-demo stat --format=%s "
    "/tmp/page159_bak2.txt 2>/dev/null"
)
check("page159 backup exists (>0 bytes)",
      out6.strip().isdigit() and int(out6.strip()) > 0,
      f"backup size: {out6.strip()} bytes")

# Summary
print("\n" + "=" * 60)
print("AD-HOC VERIFICATION SUMMARY")
print("=" * 60)
all_pass = all(s == "PASS" for s, _, _ in results)
print(f"\n{'✅ ALL ' + str(len(results)) + ' CHECKS PASSED' if all_pass else '❌ SOME CHECKS FAILED'}")
sys.exit(0 if all_pass else 1)
