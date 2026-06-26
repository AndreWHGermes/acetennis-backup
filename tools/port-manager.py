#!/opt/hermes/.venv/bin/python3
"""Port Manager — управление реестром портов Бизнес-Машины.

Использование:
  port-manager.py list               — показать все порты
  port-manager.py free               — показать свободные порты  
  port-manager.py check <PORT>       — проверить что порт реален free (ss + Caddyfile)
  port-manager.py assign <PORT> <проект> <домен>  — назначить порт (с проверкой)
  port-manager.py release <PORT>     — освободить порт
  port-manager.py status <PORT>      — детальный статус порта
  port-manager.py audit              — полная проверка реестра vs реальность
  port-manager.py conflicts          — найти конфликты между записями

Диапазон: 8085-8099
Железное правило: один порт = один проект
"""

import sys
import os
import re
import subprocess
from datetime import datetime

REGISTRY = "/opt/data/registry/ports.md"
PORT_RANGE = range(8085, 8100)  # 8085-8099


def read_registry():
    if not os.path.exists(REGISTRY):
        return []
    with open(REGISTRY) as f:
        return [l.rstrip() for l in f]


def write_registry(lines):
    os.makedirs(os.path.dirname(REGISTRY), exist_ok=True)
    with open(REGISTRY, "w") as f:
        f.write("\n".join(lines) + "\n")


def parse_table(lines):
    """Parse port table from registry markdown."""
    rows = []
    headers = []
    in_table = False
    for line in lines:
        if line.startswith("ПОРТ |"):
            headers = [h.strip() for h in line.split("|")]
            in_table = True
            continue
        if in_table and line.startswith("---"):
            continue
        if in_table and line.strip() and "|" in line and not line.startswith("#"):
            cols = [c.strip() for c in line.split("|")]
            if len(cols) >= 4:
                row = dict(zip(headers[:len(cols)], cols))
                row["_raw"] = line
                rows.append(row)
    return rows


def get_free_ports(rows):
    """Get list of actually free ports (status=free or 🔓)."""
    free = []
    busy_ports = set()
    for r in rows:
        port = r.get("ПОРТ", "").split()[0]  # Handle "8095 | 🔓 СВОБОДЕН"
        status = r.get("СТАТУС", "")
        if "СВОБОДЕН" in status or "free" in status.lower() or "🔓" in port:
            free.append(port.split()[0])
        elif port.isdigit():
            busy_ports.add(port)
    return free, busy_ports


def check_port_system(port):
    """Check if port is actually in use on the system (ss + Caddyfile)."""
    result = {"ss": False, "caddy": False, "details": ""}
    
    try:
        # Check ss
        r = subprocess.run(
            ["ssh", "-i", "/opt/data/home/.ssh/id_ed25519", 
             "root@172.17.0.1", f"ss -tlnp | grep ':{port} '"],
            capture_output=True, text=True, timeout=10
        )
        if r.stdout.strip():
            result["ss"] = True
            result["details"] += r.stdout.strip()[:100]
    except:
        pass
    
    try:
        # Check Caddyfile
        r = subprocess.run(
            ["ssh", "-i", "/opt/data/home/.ssh/id_ed25519",
             "root@172.17.0.1", f"grep -c ':{port}' /etc/caddy/Caddyfile"],
            capture_output=True, text=True, timeout=10
        )
        if r.stdout.strip() and int(r.stdout.strip()) > 0:
            result["caddy"] = True
    except:
        pass
    
    return result


def cmd_list():
    lines = read_registry()
    for l in lines:
        print(l)


def cmd_free():
    """Show free ports based on real system state."""
    free_ports = []
    
    for port_num in PORT_RANGE:
        port = str(port_num)
        result = check_port_system(port)
        if not result["ss"] and not result["caddy"]:
            free_ports.append(port)
    
    if free_ports:
        print("🔓 Свободные порты (проверено на системе):")
        print("  " + ", ".join(free_ports))
        print(f"\n  Всего: {len(free_ports)} свободных из {len(list(PORT_RANGE))}")
    else:
        print("❌ Нет свободных портов в диапазоне 8085-8099")
    
    return free_ports


def cmd_check(port):
    """Verify port is actually free on the system."""
    print(f"🔍 Проверка порта {port}...")
    
    if not port.isdigit() or int(port) not in PORT_RANGE:
        print(f"❌ Порт должен быть в диапазоне {PORT_RANGE[0]}-{PORT_RANGE[-1]}")
        return False
    
    # Check registry
    lines = read_registry()
    rows = parse_table(lines)
    for r in rows:
        if r.get("ПОРТ", "").startswith(port):
            status = r.get("СТАТУС", "")
            if "active" in status.lower():
                print(f"❌ Порт {port} ЗАНЯТ в реестре: {r.get('ПРОЕКТ', '?')}")
                return False
            print(f"   В реестре: свободен ✅")
            break
    
    # Check system (ss + Caddyfile)
    result = check_port_system(port)
    issues = []
    
    if result["ss"]:
        issues.append(f"   ❌ Слушает на системе: {result['details']}")
    else:
        print("   Система (ss): не слушает ✅")
    
    if result["caddy"]:
        issues.append(f"   ❌ Упоминается в Caddyfile")
    else:
        print("   Caddyfile: не найден ✅")
    
    if issues:
        for i in issues:
            print(i)
        print(f"   ⚠️ Вердикт: порт {port} НЕЛЬЗЯ использовать без разбора конфликтов")
        return False
    
    print(f"\n✅ Порт {port} свободен — можно назначать!")
    return True


def cmd_assign(port, project, domain=""):
    """Assign port with validation."""
    if not port.isdigit() or int(port) not in PORT_RANGE:
        print(f"❌ Порт должен быть {PORT_RANGE[0]}-{PORT_RANGE[-1]}")
        return False
    
    # First check
    if not cmd_check(port):
        return False
    
    lines = read_registry()
    today = datetime.now().strftime("%d.%m.%Y")
    new_line = f"{port} | {domain} | {project} | active | {today} | —"
    
    # Find free section and insert
    inserted = False
    new_lines = []
    free_section = False
    
    for i, line in enumerate(lines):
        # Check for exact port match
        if re.match(rf"^{port}\s*\|", line):
            print(f"❌ Порт {port} уже есть в реестре")
            return False
        
        # Mark where to insert (before СВОБОДЕН or before # Правила)
        if "СВОБОДЕН" in line and not inserted:
            # Insert before the first free port
            new_lines.append(new_line)
            inserted = True
        
        new_lines.append(line)
    
    if not inserted:
        # Append at end of table section (before ##)
        for i, line in enumerate(lines):
            if line.startswith("## ") and not inserted:
                new_lines.insert(i, new_line)
                inserted = True
                break
    
    if not inserted:
        new_lines.append(new_line)
    
    write_registry(new_lines)
    print(f"\n✅ Порт {port} назначен: {project}")
    print(f"   Домен: {domain or '—'}")
    print(f"   Дата: {today}")
    print(f"\n⚠️ Не забудь добавить блок в Caddyfile и перезагрузить!")
    return True


def cmd_release(port):
    """Mark port as free."""
    lines = read_registry()
    new_lines = []
    found = False
    
    for line in lines:
        if re.match(rf"^{port}\s*\|", line):
            parts = line.split("|")
            parts[1] = " — "
            parts[2] = " (свободен) "
            parts[3] = "free"
            parts[4] = " — "
            parts[5] = " — "
            new_lines.append("|".join(parts))
            found = True
        else:
            new_lines.append(line)
    
    if found:
        write_registry(new_lines)
        print(f"✅ Порт {port} освобождён")
        print(f"   Обнови Caddyfile и перезагрузи Caddy если блок ещё есть")
    else:
        print(f"❌ Порт {port} не найден в реестре")
    
    return found


def cmd_status(port):
    """Detailed port status."""
    lines = read_registry()
    rows = parse_table(lines)
    
    for r in rows:
        if r.get("ПОРТ", "").startswith(port):
            print(f"📊 Статус порта {port}")
            print(f"   Проект: {r.get('ПРОЕКТ', '?')}")
            print(f"   Домен: {r.get('ДОМЕН', '?')}")
            print(f"   Статус: {r.get('СТАТУС', '?')}")
            print(f"   Деплой: {r.get('ДЕПЛОЙ', '?')}")
            print(f"   Примечание: {r.get('ПРИМЕЧАНИЕ', '?')}")
            
            # Check system
            result = check_port_system(port)
            print(f"\n   Система:")
            print(f"   Слушает: {'✅ да' if result['ss'] else '❌ нет'}")
            print(f"   В Caddy: {'✅ да' if result['caddy'] else '❌ нет'}")
            
            return
    
    print(f"❌ Порт {port} не найден в реестре")


def cmd_audit():
    """Full audit: compare registry vs real system."""
    print("🔍 Полный аудит портов...\n")
    
    lines = read_registry()
    rows = parse_table(lines)
    free, busy = get_free_ports(rows)
    
    issues = []
    ok_count = 0
    
    for port_num in PORT_RANGE:
        port = str(port_num)
        result = check_port_system(port)
        
        in_registry = port in busy or port in free
        
        if result["ss"] or result["caddy"]:
            if port in free or port not in busy:
                # Port is used on system but marked free!
                issues.append(f"🔴 Порт {port}: активен на системе, но в реестре свободен")
            else:
                ok_count += 1
        else:
            if port in busy:
                issues.append(f"🟡 Порт {port}: в реестре занят, но на системе НЕ слушает (возможно мёртвый)")
            elif port in free:
                ok_count += 1
    
    print(f"\n✅ OK: {ok_count} портов")
    if issues:
        print(f"\n⚠️ Найдено {len(issues)} проблем:")
        for i in issues:
            print(f"  {i}")
    else:
        print("\n✅ Все порты в порядке — реестр соответствует реальности")
    
    # Summary
    print(f"\n📊 Сводка:")
    print(f"   Всего портов: {len(list(PORT_RANGE))}")
    print(f"   Занято: {len(busy)}")
    print(f"   Свободно: {len(free)}")
    print(f"   Проблем: {len(issues)}")


def cmd_conflicts():
    """Find duplicate port assignments."""
    lines = read_registry()
    rows = parse_table(lines)
    
    seen = {}
    conflicts = []
    
    for r in rows:
        port = r.get("ПОРТ", "").split()[0]
        if port.isdigit():
            project = r.get("ПРОЕКТ", "?")
            if port in seen:
                conflicts.append(f"🔴 Порт {port}: {seen[port]} vs {project}")
            seen[port] = project
    
    if conflicts:
        print(f"⚠️ Найдено {len(conflicts)} конфликтов:")
        for c in conflicts:
            print(f"  {c}")
    else:
        print("✅ Конфликтов нет")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "list":
        cmd_list()
    elif cmd == "free":
        cmd_free()
    elif cmd == "check" and len(sys.argv) >= 3:
        cmd_check(sys.argv[2])
    elif cmd == "assign" and len(sys.argv) >= 4:
        port = sys.argv[2]
        project = sys.argv[3]
        domain = sys.argv[4] if len(sys.argv) > 4 else ""
        cmd_assign(port, project, domain)
    elif cmd == "release" and len(sys.argv) >= 3:
        cmd_release(sys.argv[2])
    elif cmd == "status" and len(sys.argv) >= 3:
        cmd_status(sys.argv[2])
    elif cmd == "audit":
        cmd_audit()
    elif cmd == "conflicts":
        cmd_conflicts()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
