---
name: server-dashboard
description: Построить живой операционный дашборд сервера — on-demand сбор метрик (RAM, диск, CPU, Docker) через Python HTTP API + systemd + Caddy reverse proxy, без фоновых cron-задач
category: devops
---

# Server Dashboard — Live Data On-Demand

Когда нужен дашборд с состоянием сервера, который показывает **живые данные только при заходе на страницу** (не тратит ресурсы впустую на cron-обновления, которые никто не смотрит).

## Когда применять

- Есть статический HTML-дашборд с data.json, который устарел и никем не обновляется
- Cron-обновление каждые N минут избыточно (никто не смотрит дашборд 95% времени)
- Нужны живые метрики: RAM, диск, CPU, Docker, uptime, список сервисов
- Пользователь хочет «чтобы информация подтягивалась только когда кто-то заходит по ссылке»

## Архитектура (on-demand)

```
Браузер → Caddy (reverse_proxy /api/dashboard)
              ↓
         Python HTTP server (systemd-сервис, порт 8768)
              ↓
         subprocess: free, df, uptime, docker ps, /proc/loadavg, curl, stat
              ↓
         JSON response (Cache-Control: no-cache)
```

## Критический паттерн: Merge со статической базой

**⚠️ Самая частая ошибка:** если index.html ожидает разделы `projects`, `finance`, `kanban`, `agents`, `stats`, `products` и т.д., а API отдаёт только `{generated, server}` — дашборд покажет пустую страницу. 

**Решение:** брать существующий data.json как базу и мержить в него живые server-данные:

```python
import os, json

BASE_JSON_PATH = "/var/www/dashboard/data.json"
_base_cache = None
_base_mtime = 0

def load_base():
    """Читаем статический data.json один раз, обновляем кэш при изменении файла."""
    global _base_cache, _base_mtime
    mtime = os.path.getmtime(BASE_JSON_PATH)
    if _base_cache is None or mtime > _base_mtime:
        with open(BASE_JSON_PATH) as f:
            _base_cache = json.load(f)
        _base_mtime = mtime
    return _base_cache

def build_full_data():
    """Взять статическую базу, обновить только server-секцию."""
    base = load_base()
    result = dict(base)           # копируем всё: projects, finance, kanban, agents...
    result["generated"] = now     # обновляем время
    result["server"] = collect()  # вставляем живые метрики
    return result
```

## Пошаговая реализация

### 1. Python-сервис сбора данных

Стандартная библиотека — никаких зависимостей. HTTPServer + subprocess + json + os.

**Полный шаблон** (`/opt/scripts/dashboard_api.py`):

```python
from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess, json, os
from datetime import datetime

HOST, PORT = "0.0.0.0", 8768

BASE_JSON_PATH = "/var/www/dashboard/data.json"
_base_cache, _base_mtime = None, 0

def run(cmd, timeout=5):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except: return ""

def collect_server():
    """Собрать живые метрики сервера."""
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    ram = run("free -b | awk 'NR==2{print $2,$3}'")
    # парсим байты → ГБ
    ram_parts = ram.split()
    ram_total = round(int(ram_parts[0])/1024**3, 2) if len(ram_parts)>=2 else 0
    ram_used = round(int(ram_parts[1])/1024**3, 2) if len(ram_parts)>=2 else 0
    ram_pct = round(ram_used/ram_total*100) if ram_total else 0
    
    disk = run("df -BG / | awk 'NR==2{print $3,$2,$5}'").replace("G","").replace("%","").split()
    disk_used = int(disk[0]) if len(disk)>=3 else 0
    
    load = run("cat /proc/loadavg | awk '{print $1,$2,$3}'").split()
    cores = int(run("nproc") or 4)
    cpu_pct = min(round(float(load[0])/cores*100), 100) if len(load)>=1 and cores else 0
    
    return {
        "generated": now,
        "server": {
            "ram": {"used": ram_used, "total": ram_total, "pct": ram_pct},
            "disk": {"used": disk_used, ...},
            "cpu": {"cores": cores, "load": cpu_pct},
            "uptime": run("uptime -p"),
            "os": run("lsb_release -ds"),
        }
    }

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/api/dashboard", "/kanban/data"):
            base = json.load(open(BASE_JSON_PATH))
            result = dict(base)
            result["generated"] = datetime.now().strftime("%d.%m.%Y %H:%M")
            result["server"] = collect_server()
            
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False, indent=2).encode())

HTTPServer((HOST, PORT), Handler).serve_forever()
```

**Ключевые заголовки ответа:**
- `Cache-Control: no-cache, no-store, must-revalidate` — запретить браузерное кэширование
- `Access-Control-Allow-Origin: *` — CORS для кросс-доменных запросов

### 2. systemd-сервис

Создать `/etc/systemd/system/dashboard-api.service`:

```ini
[Unit]
Description=Dashboard API — live data on demand
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /opt/scripts/dashboard_api.py
Restart=always
RestartSec=5
User=root

[Install]
WantedBy=multi-user.target
```

Запустить:
```bash
systemctl daemon-reload
systemctl enable dashboard-api.service
systemctl start dashboard-api.service
```

### 3. Reverse proxy в Caddy

Добавить в Caddyfile **ДО** handle_path/root блоков:

```caddy
http://:8085 {
    # СНАЧАЛА динамический API-ендпоинт
    reverse_proxy /api/dashboard localhost:8768

    # ПОТОМ статические файлы
    handle_path /kanban* {
        root * /var/www/dashboard
        file_server
    }
}
```

**Важно**: `reverse_proxy /api/dashboard` — Caddy сам сопоставляет путь и проксирует. Должен быть выше (раньше) catch-all handle_path, иначе handle_path перехватит запрос.

После правок: `caddy reload --config /etc/caddy/Caddyfile`

### 4. Обновление фронтенда

В index.html заменить статическую загрузку data.json на динамический API:

```javascript
// Было:
fetch('/office/data.json?_=' + Date.now())

// Стало:
fetch('/api/dashboard')
```

## Проверка

```bash
# 1. API напрямую
curl -s http://localhost:8768/api/dashboard | python3 -m json.tool | head -5

# 2. API через Caddy
curl -s http://localhost:8085/api/dashboard | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['generated'])"

# 3. В браузере: открыть дашборд → F12 → Network → проверить, что /api/dashboard отдаёт 200
```

## Pitfalls

- **Порядок в Caddyfile** критичен: `reverse_proxy` с путём ДОЛЖЕН быть выше `handle_path /kanban*`, иначе маска `/kanban*` поймает `/kanban/data` раньше.
- **timeout в subprocess**: всегда ставь timeout=5 на внешние команды (особенно curl, docker ps) — один зависший вызов повесит весь API.
- **systemctl daemon-reload**: обязателен после любого изменения .service файла, иначе systemd проигнорирует изменения.
- **log_message**: переопредели `log_message()` в BaseHTTPRequestHandler, иначе каждый запрос пишется в stderr.
- **Браузерный кэш**: даже с Cache-Control заголовками, браузер может закэшировать страницу. Добавь в index.html `<meta http-equiv="Cache-Control" content="no-cache">` при необходимости.
- **Нет pip зависимостей**: HTTPServer из stdlib — всё. Если нужно больше (flask/fastapi), ставь виртуальное окружение, но для простого сбора метрик stdlib достаточно.
- **Merge-баг "пустой дашборд"**: если index.html ждёт разделы `projects`, `finance`, `kanban` и т.д., а API отдаёт только `{generated, server}` — дашборд будет пустым. Всегда мержи живые данные с полной статической базой через `dict(base)` и перезаписывай только `server`.
- **Load Average > 100%**: при расчёте CPU% из load average дели на количество ядер и капь на 100 (`min(round(load/cores*100), 100)`), иначе при пиковой нагрузке будет 200-300%.
- **systemd и docker-зависимости**: если API собирает docker-метрики, добавь `After=docker.service` и `Wants=docker.service` в systemd unit, иначе при загрузке сервера API может запуститься до docker daemon.
