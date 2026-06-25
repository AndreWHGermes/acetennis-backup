#!/usr/bin/env python3
"""Port Manager — управление реестром портов Бизнес-Машины.

Использование:
  python3 port-manager.py list            — показать все порты
  python3 port-manager.py free            — показать свободные порты
  python3 port-manager.py assign <порт> <проект> <домен> — назначить порт
  python3 port-manager.py release <порт>  — освободить порт
  python3 port-manager.py status <порт>   — статус порта
"""

import sys, json, os, re
from datetime import datetime

REGISTRY = "/opt/data/registry/ports.md"

def read_registry():
    if not os.path.exists(REGISTRY):
        return []
    with open(REGISTRY) as f:
        return f.read()

def write_registry(content):
    os.makedirs(os.path.dirname(REGISTRY), exist_ok=True)
    with open(REGISTRY, 'w') as f:
        f.write(content)

def parse_table(text):
    """Парсит таблицу из registry"""
    lines = text.split('\n')
    table_start = False
    headers = []
    rows = []
    for line in lines:
        if line.startswith('ПОРТ |'):
            table_start = True
            headers = [h.strip() for h in line.split('|')]
            continue
        if table_start and line.startswith('----'):
            continue
        if table_start and line.strip():
            cols = [c.strip() for c in line.split('|')]
            if len(cols) == len(headers):
                rows.append(dict(zip(headers, cols)))
    return rows, text

def list_ports():
    content = read_registry()
    print(content)

def free_ports():
    content = read_registry()
    rows, _ = parse_table(content)
    free = [r for r in rows if r.get('СТАТУС') == 'free']
    if free:
        print("Свободные порты:")
        for p in free:
            print(f"  {p['ПОРТ']}")
    else:
        print("Нет свободных портов (диапазон 8085-8099)")
    return [p['ПОРТ'] for p in free]

def assign_port(port, project, domain, note=""):
    content = read_registry()
    today = datetime.now().strftime("%d.%m.%Y")
    
    if f"| {port} |" in content:
        print(f"❌ Порт {port} уже занят")
        return False
    
    # Find the free section
    new_line = f"{port} | {domain} | {project} | active | {today} | {note}"
    
    # Insert before first free port
    if f"| {port} |" not in content:
        # Append to table before the nip.io section
        lines = content.split('\n')
        insert_pos = None
        for i, line in enumerate(lines):
            if line.startswith('# Nip.io') or line.startswith('#'):
                insert_pos = i
                break
        
        if insert_pos:
            lines.insert(insert_pos, new_line)
        else:
            lines.append(new_line)
        
        write_registry('\n'.join(lines))
        print(f"✅ Порт {port} назначен {project} ({domain})")
        return True

def release_port(port):
    content = read_registry()
    lines = content.split('\n')
    new_lines = []
    freed = False
    for line in lines:
        if line.startswith(f"{port} |"):
            # Mark as free
            parts = line.split('|')
            parts[3] = 'free'
            parts[4] = '—'
            parts[5] = '—'
            new_lines.append('|'.join(parts))
            freed = True
        else:
            new_lines.append(line)
    
    if freed:
        write_registry('\n'.join(new_lines))
        print(f"✅ Порт {port} освобождён")
    else:
        print(f"❌ Порт {port} не найден в реестре")
    return freed

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "list":
        list_ports()
    elif cmd == "free":
        free_ports()
    elif cmd == "assign" and len(sys.argv) >= 4:
        port = sys.argv[2]
        project = sys.argv[3]
        domain = sys.argv[4] if len(sys.argv) > 4 else ""
        note = sys.argv[5] if len(sys.argv) > 5 else ""
        assign_port(port, project, domain, note)
    elif cmd == "release" and len(sys.argv) >= 3:
        release_port(sys.argv[2])
    elif cmd == "status" and len(sys.argv) >= 3:
        content = read_registry()
        rows, _ = parse_table(content)
        port = sys.argv[2]
        for r in rows:
            if r.get('ПОРТ') == port:
                print(f"Порт {port}: {r.get('ПРОЕКТ','?')} — {r.get('СТАТУС','?')}")
                print(f"  Домен: {r.get('ДОМЕН','?')}")
                print(f"  Деплой: {r.get('ДЕПЛОЙ','?')}")
                print(f"  Примечание: {r.get('ПРИМЕЧАНИЕ','?')}")
                break
        else:
            print(f"Порт {port} не найден")
    else:
        print(__doc__)
