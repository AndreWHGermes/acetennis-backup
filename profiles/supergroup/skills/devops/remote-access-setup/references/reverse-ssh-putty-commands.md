# Reverse SSH Putty — проверенные команды

## Конфигурация Putty

- Host: `91.132.57.16` (acetennis.ru)
- Port: 22
- SSH → Tunnels → Remote: `L15556` → `localhost:5556`
- Тип: **Remote** (не Local!)
- Сохранить сессию как "Hermes Tunnel"

## Команды для пользователя

### Получить скриншот

Сначала проверить туннель:
```bash
curl http://localhost:15556/ping
# → {"ok": true}
```

Если curl не даёт ответ (сразу пусто), то:
```bash
python3 -c "import socket; s=socket.socket(); s.settimeout(3); s.connect(('127.0.0.1',15556)); s.sendall(b'GET /ping HTTP/1.0\r\nHost: localhost\r\n\r\n'); import time; time.sleep(1); print(s.recv(1024).split(b'\r\n\r\n',1)[1].decode())"
# → {"ok": true}
```

Скриншот:
```bash
python3 -c "
import socket, base64, json, time
s=socket.socket()
s.settimeout(30)
s.connect(('127.0.0.1', 15556))
s.sendall(b'GET /screenshot HTTP/1.0\r\nHost: localhost\r\n\r\n')
time.sleep(2)
resp=b''
while True:
    try: c=s.recv(65536); resp+=c
    except: break
body=resp.split(b'\r\n\r\n',1)[1]
d=json.loads(body.decode())
if d.get('ok'):
    open('/root/screen.png','wb').write(base64.b64decode(d['data']))
    print(f'OK saved /root/screen.png (WxH: {d[\"width\"]}x{d[\"height\"]}, {len(d[\"data\"])} bytes)')
else: print(f'FAIL: {d}')
"
```

### Клик мышью по координатам

```bash
python3 -c "
import socket, time
s=socket.socket(); s.settimeout(10)
s.connect(('127.0.0.1', 15556))
x=500; y=400  # ← координаты для клика
s.sendall(f'GET /click/{x}/{y} HTTP/1.0\r\nHost: localhost\r\n\r\n'.encode())
time.sleep(1); print(s.recv(4096).split(b'\r\n\r\n',1)[1].decode())
"
```

### Напечатать текст

```bash
python3 -c "
import socket, urllib.parse, time
s=socket.socket(); s.settimeout(10)
s.connect(('127.0.0.1', 15556))
text = urllib.parse.quote('notepad.exe')  # нужный текст
s.sendall(f'GET /type/{text} HTTP/1.0\r\nHost: localhost\r\n\r\n'.encode())
time.sleep(2); print(s.recv(4096).split(b'\r\n\r\n',1)[1].decode())
"
```

### Нажать клавишу (Enter, Tab, Escape, Win, Down, Up)

```bash
python3 -c "
import socket, time
s=socket.socket(); s.settimeout(10)
s.connect(('127.0.0.1', 15556))
s.sendall(f'GET /key/enter HTTP/1.0\r\nHost: localhost\r\n\r\n'.encode())
time.sleep(1); print(s.recv(4096).split(b'\r\n\r\n',1)[1].decode())
"
```

## Proxy-сервер на сервере (bridge HTTP → SSH tunnel)

Когда нужно, чтобы Hermes мог **визуально управлять ПК** через браузер (скриншот → vision → клик), а не только через команды в Putty:

### 1. Сохранить скрипт на сервере

На сервере (через Putty):
```bash
cat > /tmp/proxy_server.py << 'PYEOF'
#!/usr/bin/env python3
import http.server, socket, json, base64, time, urllib.parse

TUNNEL_HOST = '127.0.0.1'
TUNNEL_PORT = 15556

def pc_get(path, timeout=15):
    s = socket.socket(); s.settimeout(timeout)
    s.connect((TUNNEL_HOST, TUNNEL_PORT))
    s.sendall(f'GET {path} HTTP/1.0\r\nHost: localhost\r\n\r\n'.encode())
    resp = b''
    while True:
        try: c=s.recv(65536); resp+=c
        except: break
    s.close()
    return resp.split(b'\r\n\r\n',1)[1] if b'\r\n\r\n' in resp else resp

def pc_post(path, body_dict, timeout=15):
    body = json.dumps(body_dict).encode()
    s = socket.socket(); s.settimeout(timeout)
    s.connect((TUNNEL_HOST, TUNNEL_PORT))
    req = f'POST {path} HTTP/1.0\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n'
    s.sendall(req.encode() + body)
    resp = b''
    while True:
        try: c=s.recv(65536); resp+=c
        except: break
    s.close()
    return json.loads(resp.split(b'\r\n\r\n',1)[1]) if b'\r\n\r\n' in resp else {'error':'no response'}

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            path = urllib.parse.unquote(parsed.path)
            if path == '/screenshot':
                d = json.loads(pc_get('/screenshot'))
                png = base64.b64decode(d['data'])
                self.send_response(200)
                self.send_header('Content-Type','image/png')
                self.send_header('Content-Length',str(len(png)))
                self.send_header('Cache-Control','no-cache, no-store, must-revalidate')
                self.end_headers(); self.wfile.write(png)
            elif path == '/ping':
                pc_get('/ping'); self._json({'ok':True})
            elif path == '/screen_size':
                self._json(json.loads(pc_get('/screen_size')))
            elif path == '/mouse_pos':
                self._json(json.loads(pc_get('/mouse_pos')))
            elif path in ('/click','/doubleclick','/right_click','/move'):
                x=int(qs.get('x',['0'])[0]); y=int(qs.get('y',['0'])[0])
                agent_path = '/doubleclick' if path=='/doubleclick' else path
                r = pc_post(agent_path, {'x':x,'y':y}); self._json({'ok':r.get('ok',False),'x':x,'y':y})
            elif path == '/type':
                text=urllib.parse.unquote(qs.get('text',[''])[0])
                r=pc_post('/type',{'text':text}); self._json({'ok':r.get('ok',False),'text':text})
            elif path == '/key':
                key=urllib.parse.unquote(qs.get('key',[''])[0])
                r=pc_post('/key',{'key':key}); self._json({'ok':r.get('ok',False),'key':key})
            elif path == '/hotkey':
                ks=[k.strip() for k in urllib.parse.unquote(qs.get('keys',[''])[0]).replace('+',' ').split() if k.strip()]
                r=pc_post('/hotkey',{'keys':ks}); self._json({'ok':r.get('ok',False),'keys':ks})
            elif path == '/scroll':
                r=pc_post('/scroll',{'amount':int(qs.get('amount',['-3'])[0])}); self._json({'ok':r.get('ok',False)})
            else:
                self._json({'endpoints':['/ping','/screenshot','/screen_size','/mouse_pos','/click','/doubleclick','/right_click','/move','/type','/key','/hotkey','/scroll']})
        except Exception as e: self._json({'error':str(e)},500)
    def _json(self,data,status=200):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)

print('Proxy on :9999')
http.server.HTTPServer(('0.0.0.0',9999),H).serve_forever()
PYEOF
echo "Written: $(wc -l < /tmp/proxy_server.py) lines"
```

### 2. Запустить в screen (переживает закрытие Putty)

```bash
screen -dmS pc_agent python3 /tmp/proxy_server.py
sleep 2 && curl -s http://localhost:9999/ | python3 -m json.tool
# Должен показать список endpoint'ов
```

### 3. Управление через браузер (Hermes использует это напрямую)

Открыть в браузере:
- `http://91.132.57.16:9999/screenshot` — скриншот (PNG картинка)
- `http://91.132.57.16:9999/mouse_pos` — позиция мыши (JSON)
- `http://91.132.57.16:9999/move?x=500&y=400` — подвинуть мышь
- `http://91.132.57.16:9999/click?x=500&y=400` — кликнуть
- `http://91.132.57.16:9999/type?text=hello` — напечатать текст
- `http://91.132.57.16:9999/key?key=enter` — нажать клавишу
- `http://91.132.57.16:9999/hotkey?keys=ctrl+c` — комбинация клавиш

### 4. Hermes visual control loop

Через browser_navigate + browser_vision:
1. Открыть `http://91.132.57.16:9999/screenshot` → получить PNG
2. Вызвать `browser_vision(question="Опиши что видно, назови координаты")`
3. Решить что делать (click, move, type)
4. Вызвать `browser_navigate(url="http://.../click?x=500&y=400")`
5. Вернуться к шагу 1

### 5. Управление screen сессией

```bash
screen -ls                         # список сессий
screen -r pc_agent                 # подключиться (Ctrl+A, D — отключиться)
screen -S pc_agent -X quit         # остановить
pkill -f proxy_server.py           # убить процесс (если не знаешь имя сессии)
```

## ⚠️ КРИТИЧЕСКИЕ ЗАМЕЧАНИЯ

### windows_agent.py использует POST, а не GET

Ошибка, которая стоила много времени: `windows_agent.py` принимает команды click/move/type/key/hotkey **только через POST** с JSON-телом. GET-запросы не обрабатываются.

```
❌ GET /click?x=100&y=200  → {"ok": false, "error": "Неизвестно: /click"}
✅ POST /click {"x":100,"y":200} → {"ok": true}
```

Прокси-сервер на `:9999` уже конвертирует GET-параметры в POST для Windows-агента.

### PyAutoGUI Win Key может не работать

`pyautogui.press('win')` и `pyautogui.hotkey('win')` **не всегда открывают меню Пуск** на Windows 10. `Ctrl+Esc` (стандартная альтернатива) тоже может не сработать через PyAutoGUI.

**Рабочее решение:** Если нужно открыть приложение, используй `Win+R` (выполнить) + typewrite('notepad') + press('enter'). Или кликни по полю поиска в панели задач (координаты ~150, 745).

### Разные файловые системы: контейнер vs хост

Hermes живёт в Docker-контейнере. Putty подключается к хосту. `/opt/data` может быть **разным** в каждом из них:
- Файл, созданный через Putty: не виден из контейнера
- Файл, созданный внутри контейнера: не виден из Putty

Решение: передавать данные через HTTP/сокеты, а не через общую файловую систему. Putty используй для запуска серверных процессов и ввода команд, HTTP — для передачи данных (скриншоты, JSON).

### Чистка screen сессий после ошибок

Если `screen -S pc_agent -X quit` выдаёт "No screen session found" — значит сессия уже умерла. `pkill -f proxy_server.py` убивает все процессы с этим именем.

## Диагностика

| Симптом | Причина | Решение |
|---|---|---|
| `Connection refused` | Агент на ПК не запущен | Попросить запустить `python windows_agent.py` |
| `Timeout` после коннекта | Putty tunnel упал | Проверить окно Putty, если нет — переподключиться |
| Скриншот получается, но vision не видит | У модели нет vision | Использовать PIL для анализа пикселей |
| Размер скриншота 0 байт | Ошибка в JSON/strip | Проверить формат ответа |

## Примеры работы

**06.06.2026:** Скриншот успешно получен с Windows ПК (1366x768, 435KB PNG). Putty Reverse SSH tunnel на порт 15556. Команда протестирована — работает.
