#!/usr/bin/env python3
"""Skills usage report — анализирует .usage.json и выдаёт рейтинг скиллов."""
import json, os, sys
from datetime import datetime, timezone, timedelta

USAGE_PATH = os.path.expanduser("/opt/data/skills/.usage.json")
if not os.path.exists(USAGE_PATH):
    print("{} NOT FOUND".format(USAGE_PATH))
    sys.exit(1)

with open(USAGE_PATH) as f:
    data = json.load(f)

now = datetime.now(timezone.utc)
three_days_ago = now - timedelta(days=3)

# Категории
green = []   # use_count >= 5
yellow = []  # 1-4 uses
red = []     # use_count == 0
grey = []    # в каталоге но не в .usage.json

for name, stats in sorted(data.items(), key=lambda x: -x[1].get("use_count", 0)):
    uc = stats.get("use_count", 0)
    last = stats.get("last_used_at")
    last_dt = datetime.fromisoformat(last) if last else None
    
    if uc >= 5:
        green.append((name, uc, stats.get("patch_count", 0), last))
    elif uc >= 1:
        yellow.append((name, uc, stats.get("patch_count", 0), last))
    else:
        red.append((name, uc, stats.get("patch_count", 0), last))

print("=" * 60)
print("📊 SKILLS USAGE REPORT — {}".format(now.strftime("%Y-%m-%d %H:%M")))
print("=" * 60)

print()
print("🟢 АКТИВНЫЕ (use >= 5) — {} скиллов".format(len(green)))
print("-" * 60)
for name, uc, pc, last in green:
    last_str = last.split("T")[0] if last else "never"
    print("  {:3d}x  {:40s}  patches: {:3d}  last: {}".format(uc, name, pc, last_str))

print()
print("🟡 РЕДКИЕ (1-4 uses) — {} скиллов".format(len(yellow)))
print("-" * 60)
for name, uc, pc, last in yellow:
    last_str = last.split("T")[0] if last else "never"
    print("  {:3d}x  {:40s}  patches: {:3d}  last: {}".format(uc, name, pc, last_str))

print()
print("🔴 МЁРТВЫЕ (0 uses) — {} скиллов".format(len(red)))
print("-" * 60)
for name, uc, pc, last in red:
    print("  {:3d}x  {:40s}".format(uc, name))

print()
print("-" * 60)
print("ИТОГО: {} active + {} rare + {} dead = {} tracked".format(
    len(green), len(yellow), len(red), len(green) + len(yellow) + len(red)))
print()
print("💡 Предложение: отключить из каталога 🔴 мёртвые скиллы,")
print("   они не используются, но занимают место в списке при каждом запросе.")
