#!/opt/hermes/.venv/bin/python3
"""Dashboard collector — собирает живые метрики и пишет data.json"""

import json, os, subprocess, time, socket
from datetime import datetime, timezone

DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(DASHBOARD_DIR, 'data.json')
HISTORY_PATH = os.path.join(DASHBOARD_DIR, 'history.json')
MAX_HISTORY = 288  # 24h at 5min intervals
STATE_DIR = '/opt/data/state'
SCRIPTS_DIR = '/opt/data/scripts'

def sh(cmd, timeout=10, default=''):
    """Run shell command, return stdout or default on failure"""
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.stdout else default
    except Exception:
        return default

def gather_server():
    """Серверные метрики изнутри контейнера"""
    # RAM (внутри контейнера)
    mem_raw = sh("free -h | awk '/^Mem:/{print $2}'")
    mem_used = sh("free -h | awk '/^Mem:/{print $3}'")
    mem_avail = sh("free -h | awk '/^Mem:/{print $7}'")

    # Диск
    disk_total = sh("df -h / | awk 'NR==2{print $2}'")
    disk_used = sh("df -h / | awk 'NR==2{print $3}'")
    disk_free = sh("df -h / | awk 'NR==2{print $4}'")
    disk_pct = sh("df -h / | awk 'NR==2{print $5}'")

    # CPU load
    load = sh("cat /proc/loadavg | awk '{print $1,$2,$3}'")
    cores = sh("nproc")
    uptime_str = sh("uptime -p")
    uptime_sec = sh("cat /proc/uptime | awk '{printf \"%.0f\", $1}'")

    # Своп (внутри контейнера может не быть)
    swap_total = sh("free -h | awk '/^Swap:/{print $2}'")
    swap_used = sh("free -h | awk '/^Swap:/{print $3}'")

    # Docker-контейнеры (внутри)
    docker_inside = sh("docker ps --format '{{.Names}}' 2>/dev/null | wc -l")

    return {
        "ram_total": mem_raw or "7.8 ГБ",
        "ram_used": mem_used or "—",
        "ram_avail": mem_avail or "—",
        "disk_total": disk_total or "79 ГБ",
        "disk_used": disk_used or "—",
        "disk_free": disk_free or "—",
        "disk_pct": disk_pct or "—",
        "cpu_load": load,
        "cpu_cores": cores or "4",
        "uptime": uptime_str or "—",
        "uptime_hours_approx": uptime_sec or "0",
        "swap_total": swap_total or "—",
        "swap_used": swap_used or "—",
        "docker_containers_inside": docker_inside or "0"
    }

def gather_host():
    """Метрики с хоста через SSH"""
    ssh_cmd = 'ssh -i /opt/data/home/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new -o ConnectTimeout=5 root@172.17.0.1'
    
    # CPU + load с хоста (реальные)
    host_load = sh(f"{ssh_cmd} \"cat /proc/loadavg | awk '{{print \\$1,\\$2,\\$3}}'\" 2>/dev/null")
    
    # RAM host
    host_ram_total = sh(f"{ssh_cmd} \"free -h | awk '/^Mem:/{{print \\$2}}'\" 2>/dev/null")
    host_ram_used = sh(f"{ssh_cmd} \"free -h | awk '/^Mem:/{{print \\$3}}'\" 2>/dev/null")
    host_ram_avail = sh(f"{ssh_cmd} \"free -h | awk '/^Mem:/{{print \\$7}}'\" 2>/dev/null")
    
    # Диск host
    host_disk_total = sh(f"{ssh_cmd} \"df -h / | awk 'NR==2{{print \\$2}}'\" 2>/dev/null")
    host_disk_used = sh(f"{ssh_cmd} \"df -h / | awk 'NR==2{{print \\$3}}'\" 2>/dev/null")
    host_disk_free = sh(f"{ssh_cmd} \"df -h / | awk 'NR==2{{print \\$4}}'\" 2>/dev/null")
    host_disk_pct = sh(f"{ssh_cmd} \"df -h / | awk 'NR==2{{print \\$5}}'\" 2>/dev/null")
    
    # Контейнеры Docker swarm с хоста
    raw_containers = sh(f"{ssh_cmd} \"docker ps --format '{{{{.Names}}}}\\t{{{{.Status}}}}\\t{{{{.Ports}}}}' 2>/dev/null\"", timeout=15)
    containers = []
    if raw_containers:
        for line in raw_containers.split('\n'):
            parts = line.split('\t')
            if len(parts) >= 1:
                containers.append({
                    "name": parts[0],
                    "status": parts[1] if len(parts) > 1 else "?",
                    "ports": parts[2] if len(parts) > 2 else ""
                })

    # docker stats (первые 5)
    docker_stats_raw = sh(f"{ssh_cmd} \"docker stats --no-stream --format '{{{{.Name}}}}\\t{{{{.CPUPerc}}}}\\t{{{{.MemPerc}}}}' 2>/dev/null\"", timeout=15)
    
    # Traefik статус
    traefik_cpu = ""
    for line in (docker_stats_raw or '').split('\n'):
        if 'traefik' in line.lower():
            traefik_cpu = line.split('\t')[1] if '\t' in line else "?"

    # Swarm
    swarm_status = sh(f"{ssh_cmd} \"docker info 2>/dev/null | grep -i 'Swarm:' | head -1\" 2>/dev/null")
    
    host_uptime = sh(f"{ssh_cmd} \"uptime -p\" 2>/dev/null")

    return {
        "host_load": host_load,
        "host_ram_total": host_ram_total,
        "host_ram_used": host_ram_used,
        "host_ram_avail": host_ram_avail,
        "host_disk_total": host_disk_total,
        "host_disk_used": host_disk_used,
        "host_disk_free": host_disk_free,
        "host_disk_pct": host_disk_pct,
        "host_uptime": host_uptime,
        "traefik_cpu": traefik_cpu or "?",
        "swarm_status": swarm_status or "?",
        "containers": containers
    }

def gather_hermes():
    """Метрики Hermes-процесса — только значимые"""
    hermes_procs = []
    # Только Python/Node/Chrome — значимые процессы
    raw = sh("ps aux | grep -E '(python3.*hermes|python3.*gateway|python3.*collector|node .*yonote|chrome-headless|agent-browser)' | grep -v grep", timeout=5)
    for line in (raw or '').split('\n'):
        parts = line.split()
        if len(parts) >= 10:
            hermes_procs.append({
                "pid": parts[1],
                "cpu": parts[2],
                "mem": parts[3],
                "cmd": parts[10] if len(parts) > 10 else parts[7]
            })

    # CPU и memory gateway процесса
    gw = sh("ps aux | grep 'python3.*gateway' | grep -v grep | awk '{print $3,$4}'", timeout=3)

    return {
        "processes": hermes_procs,
        "hermes_cpu_pct": gw.split()[0] if gw else "0",
        "hermes_mem_pct": gw.split()[1] if gw else "0"
    }

def gather_state():
    """Чтение state-файлов"""
    result = {"failed_tasks": [], "opportunities": [], "agent_performance": {}, "events_today": 0}
    
    # failed_tasks
    try:
        with open(f'{STATE_DIR}/failed_tasks.json') as f:
            data = json.load(f)
            result['failed_tasks'] = data.get('failed', [])
    except: pass

    # opportunities
    try:
        with open(f'{STATE_DIR}/opportunities.json') as f:
            data = json.load(f)
            result['opportunities'] = data.get('opportunities', [])
    except: pass

    # agent_performance
    try:
        with open(f'{STATE_DIR}/agent_performance.json') as f:
            result['agent_performance'] = json.load(f).get('agents', {})
    except: pass

    # system_events сегодня
    try:
        today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        with open(f'{STATE_DIR}/system_events.log') as f:
            count = 0
            for line in f:
                if today in line:
                    count += 1
            result['events_today'] = count
    except: pass

    return result

def gather_cron(cron_list):
    """Обогащаем cron-задачи из реального списка"""
    cron_statuses = []
    now_ts = time.time()
    for job in cron_list:
        cron_statuses.append({
            "name": job.get("name", "?"),
            "schedule": job.get("schedule", "?"),
            "type": "no_agent" if job.get("no_agent") else ("profile" if job.get("profile") else "LLM"),
            "last_run": job.get("last_run_at", ""),
            "last_status": job.get("last_status", "?"),
            "enabled": job.get("enabled", True),
            "next_run": job.get("next_run_at", "")
        })
    return cron_statuses


def main():
    start = time.time()
    
    # Сбор метрик
    server = gather_server()
    host = gather_host()
    hermes = gather_hermes()
    state = gather_state()

    # Сбор реальных cron-ов через Hermes
    cron_list = []
    try:
        # Читаем cron_store.json если есть
        cron_path = '/opt/hermes/state/cron_store.json'
        if os.path.exists(cron_path):
            with open(cron_path) as f:
                raw_cron = json.load(f)
                cron_list = raw_cron if isinstance(raw_cron, list) else raw_cron.get('jobs', [])
    except:
        pass

    # Агенты (статический состав, динамические метрики)
    agents = [
        {"id":"hermes","name":"Hermes","role":"Оркестратор / Шлюз","emoji":"🧠","status":"online","mode":"always-on","ram":f"{hermes.get('hermes_mem_pct','?')}% CPU","desc":"Главный агент. В личном чате — оркестратор. В супергруппе — шлюз."},
        {"id":"cp","name":"Chief Programmer","role":"Главный Программист","emoji":"👨‍💻","status":"online","mode":"always-on","ram":"~150 МБ","desc":"Пишет код через Cloud Code (DeepSeek). Terminal, Git, файлы."},
        {"id":"keeper","name":"Keeper","role":"Хранитель","emoji":"📜","status":"online","mode":"always-on","ram":"~150 МБ","desc":"Память системы. State-файлы, бэкапы GitHub, Weekly Review."},
        {"id":"mk","name":"Master Keys","role":"Мастер Ключей","emoji":"🔑","status":"online","mode":"always-on","ram":"~150 МБ","desc":"Хранит ключи в Vault. Ежедневная проверка. Dead key detection."},
        {"id":"scout","name":"Scout","role":"Скаут-Исследователь","emoji":"🔍","status":"online","mode":"on-demand","ram":"0 МБ","desc":"Ищет инструменты, Opportunity Score. Мониторинг 2 раза в день."},
        {"id":"rlm","name":"RLM Analyst","role":"RLM Аналитик","emoji":"🔬","status":"online","mode":"on-demand","ram":"0 МБ","desc":"Расчёты, Risk Score. Рекурсивное дробление задач."},
        {"id":"critic","name":"Critic","role":"Критик","emoji":"🎯","status":"online","mode":"on-demand","ram":"0 МБ","desc":"Оценка качества по 10-балльной шкале."},
        {"id":"synth","name":"Synthesizer","role":"Синтезатор","emoji":"🧩","status":"online","mode":"on-demand","ram":"0 МБ","desc":"Собирает мнения критиков, даёт итог."},
        {"id":"copy","name":"Copywriter","role":"Копирайтер","emoji":"✍️","status":"online","mode":"on-demand","ram":"0 МБ","desc":"Тексты, статьи, лендинги, SEO. Humanizer."},
        {"id":"design","name":"Designer","role":"Дизайнер","emoji":"🎨","status":"online","mode":"on-demand","ram":"0 МБ","desc":"Дизайн-системы: DESIGN.md → реализация → REVIEW."}
    ]

    # Проекты (обновляем статусы)
    host_disk_free = host.get("host_disk_free", server.get("disk_free", "—"))
    projects = [
        {"name":"Лестницы на заказ","status":"активен","site":"spbstairs.info","tech":"CRM v4.0, Python","tasks":5,"done":3,"note":"Текущий проект"},
        {"name":"Теннис (acetennis)","status":"стабилен","site":"acetennis.ru","tech":"Hasura + PostgreSQL","tasks":2,"done":1,"note":f"Контейнеров: {len([c for c in host.get('containers',[]) if 'acetennis' in c.get('name','')])}"},
        {"name":"RoboDog лендинг","status":"активен","site":"robodog.91.132.57.16.nip.io:8085","tech":"WordPress","tasks":1,"done":0,"note":"Нужен контент"},
        {"name":"VPN-сервер","status":"работает","site":"—","tech":"WireGuard","tasks":0,"done":0,"note":"Стабилен"},
        {"name":"Hermes Agent","status":"активен","site":"—","tech":"Hermes + DeepSeek","tasks":10,"done":8,"note":f"{len(host.get('containers',[]))} контейнеров на хосте"}
    ]

    # Финансы (с динамикой)
    finances = [
        {"source":"DeepSeek API","amount":"~$0.50/день","status":"ок"},
        {"source":"Google Gemini","amount":"бесплатно","status":"ок"},
        {"source":"Сервер Hetzner","amount":"€8/мес","status":"ок"},
        {"source":"Домен spbstairs.info","amount":"~700₽/год","status":"ок"},
        {"source":"SSL (Let's Encrypt)","amount":"бесплатно","status":"ок"}
    ]

    # Business Pipeline
    opps = state.get('opportunities', [])
    proposed = [o for o in opps if o.get('status') == 'proposed']
    approved = [o for o in opps if o.get('status') == 'approved']
    rejected = [o for o in opps if o.get('status') == 'rejected']
    
    pipeline = {
        "total_opportunities": len(opps),
        "proposed": len(proposed),
        "approved": len(approved),
        "rejected": len(rejected),
        "avg_score": round(sum(o.get('score', 0) for o in opps) / len(opps), 1) if opps else 0,
        "events_today": state.get('events_today', 0),
        "failed_tasks_count": len(state.get('failed_tasks', [])),
        "scout_tasks_done": state.get('agent_performance', {}).get('scout', {}).get('tasks_completed', 0),
        "analyst_tasks_done": state.get('agent_performance', {}).get('analyst', {}).get('tasks_completed', 0)
    }

    # Docker info с хоста
    all_containers = host.get('containers', [])
    docker_info = {
        "total": len(all_containers),
        "running": len([c for c in all_containers if 'Up' in c.get('status', '')]),
        "traefik_cpu": host.get('traefik_cpu', '?'),
        "swarm": host.get('swarm_status', '?'),
        "list": all_containers
    }

    # Сборка финального JSON
    output = {
        "updated_at": datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        "updated_ago": f"{int(time.time() - start)}s",
        "agents": agents,
        "server": {
            "ram": server.get('ram_total', '—'),
            "ram_used": server.get('ram_used', '—'),
            "ram_avail": server.get('ram_avail', '—'),
            "disk": server.get('disk_total', '—'),
            "disk_used": server.get('disk_used', '—'),
            "disk_free": server.get('disk_free', '—'),
            "disk_pct": server.get('disk_pct', '—'),
            "cpu_load": server.get('cpu_load', '—'),
            "cpu_cores": server.get('cpu_cores', '—'),
            "swap_total": server.get('swap_total', '—'),
            "swap_used": server.get('swap_used', '—'),
            "uptime": server.get('uptime', '—'),
            "docker_containers": server.get('docker_containers_inside', '0')
        },
        "host": host.get('host_disk_free') and {
            "load": host.get('host_load', '—'),
            "ram_total": host.get('host_ram_total', '—'),
            "ram_used": host.get('host_ram_used', '—'),
            "ram_avail": host.get('host_ram_avail', '—'),
            "disk_total": host.get('host_disk_total', '—'),
            "disk_used": host.get('host_disk_used', '—'),
            "disk_free": host.get('host_disk_free', '—'),
            "disk_pct": host.get('host_disk_pct', '—'),
            "uptime": host.get('host_uptime', '—')
        } or None,
        "docker": docker_info,
        "hermes": hermes,
        "projects": projects,
        "finances": finances,
        "pipeline": pipeline,
        "cron": gather_cron(cron_list),
        "state": state,
        "build_time": round(time.time() - start, 2)
    }

    # Пишем data.json
    with open(DATA_PATH, 'w') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Dashboard updated: {len(agents)} agents, {len(projects)} projects, "
          f"{len(all_containers)} containers, {len(opps)} opportunities")
    print(f"   Build time: {output['build_time']}s")
    print(f"   File size: {os.path.getsize(DATA_PATH)} bytes")

    # Сохраняем историческую точку для графиков
    save_history(output)

def save_history(data):
    """Сохраняем time-series точку (CPU load, RAM, диск)"""
    try:
        s = data.get('server', {})
        load1 = parse_load(s.get('cpu_load', '0'))
        cores = int(s.get('cpu_cores', 4)) or 4
        cpu_pct = min(round((load1 / cores) * 100), 999)

        ram_str = s.get('ram_used', '0').replace('Gi','').replace('G','').replace(',','.')
        ram_val = round(float(ram_str), 1) if ram_str.replace('.','').isdigit() else 0

        disk_str = s.get('disk_pct', '0').replace('%','')
        disk_val = int(disk_str) if disk_str.isdigit() else 0

        point = {
            "t": data.get("updated_at", ""),
            "cpu": cpu_pct,
            "ram": ram_val,
            "disk": disk_val,
            "agents": len(data.get('agents', [])),
            "containers": data.get('docker', {}).get('total', 0),
            "events": data.get('pipeline', {}).get('events_today', 0)
        }

        history = []
        if os.path.exists(HISTORY_PATH):
            try:
                with open(HISTORY_PATH) as f:
                    history = json.load(f)
            except: pass

        history.append(point)
        # Держим 288 точек (24 ч)
        if len(history) > MAX_HISTORY:
            history = history[-MAX_HISTORY:]

        with open(HISTORY_PATH, 'w') as f:
            json.dump(history, f, ensure_ascii=False)
        print(f"   History: {len(history)} points")
    except Exception as e:
        print(f"   History error: {e}")

def parse_load(s):
    """Парсим load average"""
    if not s or s == '—': return 0
    try: return float(s.split(' ')[0])
    except: return 0

def sync_to_host():
    """Синхронизация файлов на хост (Caddy) через SCP"""
    host = 'root@172.17.0.1'
    key = '/opt/data/home/.ssh/id_ed25519'
    dst = '/var/www/dashboard/'
    scp_opts = f'-o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -i {key} -q'
    for fname in ['index.html', 'data.json', 'history.json']:
        src = os.path.join(DASHBOARD_DIR, fname)
        if os.path.exists(src):
            subprocess.run(
                f'scp {scp_opts} {src} {host}:{dst}{fname}',
                shell=True, capture_output=True, timeout=20
            )

if __name__ == '__main__':
    main()
    try:
        sync_to_host()
    except Exception as e:
        print(f"⚠️ Host sync failed: {e}")
