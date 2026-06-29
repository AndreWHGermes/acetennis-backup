#!/usr/bin/env python3
"""Fix frontend.js — add gbm-slider-free handler properly."""
import re, sys

path = "/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.js"

with open(path, "r") as f:
    content = f.read()

# Fix 1: Broken gbm-slider-free line — replace with proper multiline block
old = '''} else if (el.classList.contains(gbm-slider-free)) {            base.slidesPerView = auto;            base.spaceBetween = 12;            base.slidesOffsetBefore = 16;            base.slidesOffsetAfter = 0;            base.freeMode = true;            base.freeModeMomentum = true;            base.freeModeMomentumRatio = 1;}/'''

new = '''        } else if (el.classList.contains("gbm-slider-free")) {
            base.slidesPerView = "auto";
            base.spaceBetween = 12;
            base.slidesOffsetBefore = 16;
            base.slidesOffsetAfter = 0;
            base.freeMode = true;
            base.freeModeMomentum = true;
            base.freeModeMomentumRatio = 1;
        }'''

if old in content:
    content = content.replace(old, new)
    print("FIX1: gbm-slider-free handler fixed")
else:
    print("WARN: Fix1 pattern not found, trying regex...")
    content = re.sub(
        r'}\s*else\s+if\s*\(el\.classList\.contains\(gbm-slider-free\)\)\s*\{.*?base\.slidesPerView\s*=\s*auto;.*?base\.freeModeMomentumRatio\s*=\s*1;\s*}\s*/',
        new,
        content,
        flags=re.DOTALL
    )
    print("FIX1: applied regex fallback")

# Fix 2: Fix initAll querySelectorAll — remove doubled part and add gbm-slider-free
content = re.sub(
    r'document\.querySelectorAll\("[^"]*"\)\'[^\']*\'\)',
    'document.querySelectorAll(\'.gbm-slider, .gbm-slider-2, .gbm-slider-3, .gbm-slider-mob, .gbm-slider-free\')',
    content
)

old_query = 'document.querySelectorAll(\'.gbm-slider, .gbm-slider-2, .gbm-slider-3, .gbm-slider-mob\')'
new_query = 'document.querySelectorAll(\'.gbm-slider, .gbm-slider-2, .gbm-slider-3, .gbm-slider-mob, .gbm-slider-free\')'
if old_query in content:
    content = content.replace(old_query, new_query)
    print("FIX2: initAll query updated")

count_all = content.count('.gbm-slider-free')
print(f"VERIFY: gbm-slider-free occurrences: {count_all}")

qs_count = content.count('querySelectorAll')
print(f"VERIFY: querySelectorAll count: {qs_count}")

with open(path, "w") as f:
    f.write(content)

for i, line in enumerate(content.split("\n"), 1):
    if "gbm-slider-free" in line or "querySelectorAll" in line:
        print(f"  L{i}: {line.strip()}")

print("DONE")
