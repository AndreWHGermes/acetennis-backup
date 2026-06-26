#!/usr/bin/env python3
"""Skills optimizer v2 — рейтинг использования + безопасная чистка.

Показывает сколько раз каждый скилл использован, помогает понять какие нужны.
Автоматически отключает только те, что:
  - use_count == 0
  - созданы больше 7 дней назад
  - не в списке защищённых

Использование:
  python3 /opt/data/scripts/skills-optimizer.py          # отчёт
  python3 /opt/data/scripts/skills-optimizer.py --apply   # отключить мёртвые
  python3 /opt/data/scripts/skills-optimizer.py --ratings # показать рейтинг
"""
import json, os, sys
from pathlib import Path
from datetime import datetime, timezone, timedelta

SKILLS_DIR = Path("/opt/data/skills")
USAGE_FILE = SKILLS_DIR / ".usage.json"
CONFIG_FILE = Path("/opt/data/config.yaml")

# Скиллы, которые НИКОГДА не отключаем, даже если не используются
PROTECTED = {
    # Критичные для работы
    "hermes-agent", "memory-hygiene", "supergroup-team-protocol",
    "agent-routing", "multi-agent-system", "system-audit", "fixic",
    "agent-profile-management",
    # Соцсети — пользователь планирует подключать
    "xurl", "yuanbao", "youtube-content", "gif-search", "dogfood", "openhue",
}

def load_usage():
    if not USAGE_FILE.exists():
        return {}
    with open(USAGE_FILE) as f:
        return json.load(f)

def scan_all_skills():
    """Сканирует каталог скиллов, возвращает {имя: {desc, path, created, cat}}"""
    skills = {}
    for root, dirs, files in os.walk(SKILLS_DIR):
        if "SKILL.md" not in files:
            continue
        if "/." in root or "/_" in root:
            continue
        
        name = os.path.basename(root)
        
        # Определяем категорию
        rel = os.path.relpath(root, SKILLS_DIR)
        cat = os.path.dirname(rel) if '/' in rel else ''
        
        desc = ""
        created = None
        try:
            with open(os.path.join(root, "SKILL.md")) as f:
                content = f.read()
                for line in content.split('\n'):
                    if line.startswith('description:'):
                        desc = line.strip()[12:].strip("\"' ")
                    elif line.startswith('created_at:'):
                        try:
                            created = datetime.fromisoformat(line.strip()[11:].strip())
                        except:
                            pass
        except:
            pass
        
        skills[name] = {"desc": desc, "cat": cat, "created": created}
    
    return skills

def render_rating(use_count):
    """Визуальный рейтинг использования"""
    if use_count >= 50:
        return "🔥🔥🔥"
    elif use_count >= 20:
        return "🔥🔥"
    elif use_count >= 10:
        return "🔥"
    elif use_count >= 5:
        return "⭐"
    elif use_count >= 1:
        return "🔸"
    else:
        return "⚪"

def main():
    usage = load_usage()
    all_skills = scan_all_skills()
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    
    # Build lookup: name -> total use_count
    use_lookup = {}
    for name, stats in usage.items():
        uc = stats.get("use_count", 0)
        short = name.split("/")[-1]
        # Take the max if multiple entries
        if short in use_lookup:
            use_lookup[short] = max(use_lookup[short], uc)
        else:
            use_lookup[short] = uc
        if name not in use_lookup or use_lookup.get(name, 0) < uc:
            use_lookup[name] = uc
    
    mode = "report"
    if "--apply" in sys.argv:
        mode = "apply"
    if "--ratings" in sys.argv:
        mode = "ratings"
    
    if mode == "ratings":
        print("📊 РЕЙТИНГ ИСПОЛЬЗОВАНИЯ СКИЛЛОВ")
        print("=" * 60)
        print()
        
        # Sort by usage descending
        ranked = []
        for name, info in all_skills.items():
            uc = use_lookup.get(name, 0)
            ranked.append((uc, name, info))
        ranked.sort(reverse=True)
        
        for uc, name, info in ranked:
            rating = render_rating(uc)
            cat = f"[{info['cat']}]" if info['cat'] else ""
            print(f"  {rating}  {name:45s}  use={uc:3d}  {cat}")
        
        print()
        print(f"  Всего: {len(ranked)} скиллов")
        print(f"  {sum(1 for uc,_,_ in ranked if uc==0)} ни разу не использованы")
        return
    
    # Report or apply mode
    active = []
    to_disable = []
    borderline = []
    
    for name, info in sorted(all_skills.items()):
        uc = use_lookup.get(name, 0)
        created = info.get("created")
        
        if name in PROTECTED:
            active.append((name, uc, "🔒", info["cat"]))
        elif uc > 0:
            active.append((name, uc, render_rating(uc), info["cat"]))
        elif created and (now - created) > timedelta(days=7):
            to_disable.append((name, uc, info["cat"], info["desc"][:60]))
        else:
            # use_count == 0 AND less than 7 days old — too early to judge
            days = (now - created).days if created else 0
            borderline.append((name, uc, info["cat"], days, info["desc"][:60]))
    
    print("=" * 60)
    print(f"📊 SKILLS OPTIMIZER v2 — {len(all_skills)} skills total")
    print("=" * 60)
    
    print(f"\n🟢 АКТИВНЫЕ ({len(active)}):")
    for name, uc, tag, cat in sorted(active):
        cat_str = f" [{cat}]" if cat else ""
        print(f"  {tag}  {name:45s}  use={uc:3d}{cat_str}")
    
    print(f"\n🟡 НОВЫЕ (ещё не оценены) ({len(borderline)}):")
    for name, uc, cat, days, desc in sorted(borderline):
        cat_str = f" [{cat}]" if cat else ""
        age = f" ({days}д)" if days > 0 else " (менее дня)"
        print(f"  ⚪  {name:45s}  {age}{cat_str}")
    
    print(f"\n🔴 МЁРТВЫЕ (>7д без использования) ({len(to_disable)}):")
    for name, uc, cat, desc in sorted(to_disable):
        cat_str = f" [{cat}]" if cat else ""
        print(f"  ⚪  {name:45s}{cat_str}")
    
    print("\n" + "-" * 60)
    print(f"Активных: {len(active)} | Новых: {len(borderline)} | Мертвых: {len(to_disable)}")
    
    if mode == "apply":
        if not to_disable:
            print("\n✅ Отключать нечего — мёртвых скиллов нет")
            return
        
        # Read current config
        with open(CONFIG_FILE) as f:
            raw = f.read()
        
        # Find the disabled section
        if "  disabled:\n" not in raw:
            print("❌ В config.yaml нет секции disabled")
            return
        
        # Add new skills to the existing disabled list
        new_names = {name for name, _, _, _ in to_disable}
        
        # Check which are already disabled
        already_disabled = set()
        for line in raw.split('\n'):
            if line.startswith('  - '):
                already_disabled.add(line.strip('  - '))
        
        really_new = new_names - already_disabled
        
        if not really_new:
            print("\n✅ Новых скиллов для отключения нет")
            return
        
        # Insert new disabled skills before the closing of the list
        insert_point = raw.find('\n', raw.find('  disabled:\n'))
        insert_point += 1
        
        new_lines = ''.join(f"  - {name}\n" for name in sorted(really_new))
        raw = raw[:insert_point] + new_lines + raw[insert_point:]
        
        with open(CONFIG_FILE, 'w') as f:
            f.write(raw)
        
        print(f"\n✅ Отключено {len(really_new)} новых скиллов")
        print(f"   Всего в disabled: {len(already_disabled) + len(really_new)}")
        print(f"⚠️  Нужен /reset чтобы изменения вступили в силу")
    else:
        print(f"\n💡 Чтобы применить: python3 {sys.argv[0]} --apply")
        print(f"💡 Чтобы увидеть рейтинг: python3 {sys.argv[0]} --ratings")

if __name__ == "__main__":
    main()
