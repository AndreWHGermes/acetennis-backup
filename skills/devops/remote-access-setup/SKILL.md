---
name: remote-access-setup
description: Установка и настройка удалённого доступа к Windows ПК пользователя. AnyDesk, RustDesk, Chrome Remote Desktop, Tailscale+RDP, XFCE+VNC. Проверка совместимости с сервером (Debian без GUI).
---

# Remote Access Setup

## Методология — что предлагать в первую очередь (костяк)

1. **Tailscale + RDP** — лучший вариант. Встроенный RDP, CLI на сервере, VPN-сеть, без GUI. Но требует установки на Windows + вход в аккаунт.
2. **XFCE + VNC + AnyDesk/RustDesk** — если GUI критичен. Установка графического окружения на сервер (Debian), внутри него AnyDesk/RustDesk для подключения к ПК. ~500MB веса.
3. **WinRM** — только терминал, без GUI. Встроен в Windows, работает через командную строку.
4. **Chrome Remote Desktop** — если работает Windows Installer. MSI-установщик.

## Критические правила (из опыта потери времени)

### Windows Installer может быть сломан — проверять перед MSI
Ошибка 1603 "The Windows Installer Service could not be accessed" — частая проблема на Windows. Поражает ВСЕ MSI-установщики: Chrome Remote Desktop, Radmin Viewer/Server (.msi), TightVNC (MSI), и любые другие .msi пакеты.
- **Приоритет:** ZIP/portable-версии → .exe установщики → .msi в последнюю очередь
- AnyDesk.exe — работает без установки, лучший выбор при сломанном Installer
- Radmin VPN тоже доступен как .exe установщик (не .msi)
- Если .msi — можно попробовать `msiexec /i <file.msi> /quiet /norestart` через cmd, но обычно тоже не работает
- **Чинить Windows Installer:** `net stop msiserver` → `reg delete HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Installer /f` → `reg delete HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Installer\UserData /f` → `msiexec /unregister` → `msiexec /regserver`

### AnyDesk на Linux сервере — исправление PulseAudio краша
AnyDesk на сервере падает с `Assertion 'c' failed at pulse/context.c:1238` — проблема PulseAudio в headless-окружении. Решение:
```bash
# Создать враппер-скрипт
cat > ~/anydesk_connect.sh << 'EOF'
#!/bin/bash
export DISPLAY=:1
export PULSE_SERVER=none
export PULSE_RUNTIME_PATH=
exec /usr/bin/anydesk "$@"
EOF
chmod +x ~/anydesk_connect.sh

# Использовать для подключения
~/anydesk_connect.sh <ID_ПК>
```

AnyDesk CLI формат: `anydesk <9-значный_ID>` (без пробелов, в одной строке). Процесс висит в ожидании соединения без вывода — это нормально.

### Проверять совместимость с сервером ДО предложения
AnyDesk/RustDesk → требуют GUI (GTK/X11). На сервере без GUI (Debian headless):
- ❌ AnyDesk напрямую: `SERVICE_NOT_RUNNING` + `cannot open display:` (ошибка GTK)
- ❌ RustDesk напрямую: то же самое
- ✅ AnyDesk/RustDesk ВНУТРИ XFCE+VNC сессии: работает

### Проверять Windows пользователя
- Chrome Remote Desktop требует MSI → Windows Installer service. Если сломан — не работает.
- AnyDesk/RustDesk — устанавливаются как `.exe`, не требуют Windows Installer.

### Не предлагать отвергнутые решения
- Пользователь сказал "нет" Google Assistant — не предлагать снова
- Пользователь сказал "SMS-идея неадекватна" — не возвращаться
- Если пользователь сказал "мы это уже обсуждали" — немедленно переключиться
- Вести мысленный список отвергнутых решений в текущей сессии

### Учитывать регион (РФ)
- Telegram только через VPN
- Google сервисы могут быть недоступны без VPN
- RustDesk публичный сервер требует регистрацию (для РФ может быть недоступен)
- Cloudflare работает, trycloudflare туннели протухают

## Решение 1: XFCE + VNC + AnyDesk/RustDesk (ПРОВЕРЕНО, РАБОТАЕТ)

Когда сервер Debian без GUI, а нужно запустить AnyDesk/RustDesk для управления Windows ПК:

```bash
# 1. Установить лёгкое графическое окружение + VNC + программы
sudo apt update
sudo apt install -y xfce4 xfce4-goodies tigervnc-standalone-server firefox-esr

# 2. Настроить VNC пароль
mkdir -p ~/.vnc
echo "gvox2026" | vncpasswd -f > ~/.vnc/passwd
chmod 600 ~/.vnc/passwd

# 3. Запустить VNC сервер (порт 5901)
vncserver -localhost no -geometry 1280x720 -depth 24 :1

# 4. Установить AnyDesk внутри VNC
sudo apt install -y anydesk
export DISPLAY=:1
anydesk --get-id        # Получить ID для подключения с ПК

# 5. Запустить AnyDesk в фоне внутри VNC
export DISPLAY=:1
anydesk &
```

**Вес:** ~500-600MB (XFCE + Firefox + AnyDesk)
**Свободно на сервере (типично):** 23ГБ — хватает
**Потребление RAM:** ~300-500MB для XFCE + AnyDesk

### Известные проблемы AnyDesk/RustDesk в XFCE

- **Ошибка IPC при прямом соединении** — AnyDesk не может установить прямое P2P-соединение с ПК. Статус: `desk_rt_ipc_error`, сообщение "Сессия закончилась неожиданно". Клиент пишет "Клиент не в сети" / "This workstation is unavailable". Решение: нажать "Повтор" (Retry) несколько раз или переключиться на RustDesk.
- **RustDesk публичный сервер блокирует** — "The connection is not allowed. Due to ongoing scamming and botnet abuse, this public server currently requires users to log in." Решение: настроить свой relay-сервер (см. Решение 2).
- **RustDesk при подключении к своему relay**: "Failed to connect to 172.17.0.2:21116" — внутренний Docker IP не виден с ПК пользователя. Решение: указывать внешний IP сервера (91.132.57.16). Если порты не открыты хостингом — порты блокируются провайдером, relay не сработает.
- **RustDesk relay ключ** — после перезапуска сервера ключ может измениться (если стёрлась директория). Проверить: `cat /opt/data/rustdesk-server/id_ed25519.pub`.

## Решение 2: Свой RustDesk Relay-сервер

Когда публичный RustDesk сервер требует регистрацию:

```bash
# Скачать и установить серверную часть
wget "https://github.com/rustdesk/rustdesk-server/releases/download/1.1.12/rustdesk-server-hbbs_1.1.12_amd64.deb"
wget "https://github.com/rustdesk/rustdesk-server/releases/download/1.1.12/rustdesk-server-hbbr_1.1.12_amd64.deb"
sudo dpkg -i hbbs.deb hbbr.deb

# Запустить (без systemd, напрямую)
mkdir -p /opt/data/rustdesk-server
cd /opt/data/rustdesk-server
hbbs &    # Сигнальный сервер (порт 21116)
hbbr &    # Relay сервер (порт 21117)

# Получить публичный ключ для клиента
cat id_ed25519.pub
# Вывод: +8SNSqH5brweF8SL2bOEjUaZXeApV8WlQyYlkND8gv8=

# IP сервера (для клиента)
hostname -I | awk '{print $1}'
# Вывод: 172.17.0.2
```

**Настройка клиента (Windows ПК):**
RustDesk → Настройки → Сеть → 
- ID сервера: `<IP сервера>`
- Реле: `<IP сервера>`  
- Ключ: `<публичный ключ>`

## Computer Use — AI-управление Windows ПК (мышь/клавиатура)

Когда AI-агент (Hermes) должен **самостоятельно управлять Windows ПК** — двигать мышь, кликать, печатать текст, видеть экран.

### Архитектура (проверенный паттерн Anthropic Computer Use)

Все решения работают по одному принципу:
1. **Screenshot** — сделать снимок экрана Windows ПК
2. **Vision** — AI смотрит на картинку, решает что делать
3. **Action** — AI вызывает функцию мыши/клавиатуры (click X Y, type "text")
4. **Loop** — повторить

### Решение: MCP-сервер на Windows через PyAutoGUI

Самый практичный путь для нашего случая — запустить на ПК Python-скрипт, который слушает команды от агента:

```python
# core.py — MCP-сервер управление ПК (100 строк)
import pyautogui, base64, io, json
from PIL import Screenshot

def screenshot():
    img = pyautogui.screenshot()
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return base64.b64encode(buf.getvalue()).decode()

def mouse_move(x, y):
    pyautogui.moveTo(x, y)

def click(x=None, y=None):
    if x and y: pyautogui.click(x, y)
    else: pyautogui.click()

def type_text(text):
    pyautogui.typewrite(text, interval=0.01)

def press_key(key):
    pyautogui.press(key)

def scroll(amount):
    pyautogui.scroll(amount)
```

**Запуск на Windows (без установки, portable):**
- В Python должен быть установлен `pyautogui`, `Pillow`
- Всё работает без MSI — достаточно распаковать portable Python + pip
- Запускать можно через cmd/PowerShell

**Как Hermes использует это:**
1. Пользователь запускает скрипт на ПК (команда через Telegram или голос)
2. Скрипт открывает HTTP/MCP-сокет на локальном порту
3. Hermes вызывает `screenshot()` → смотрит → вызывает `click(x,y)` / `typetext("...")`
4. Каждый скриншот ≈ 1-2MB base64 — нужно сжимать

### Альтернативы PyAutoGUI

| Инструмент | Установка | Особенность |
|---|---|---|
| **PyAutoGUI** ⭐ | pip install | Кроссплатформенный, screenshot + mouse + keyboard |
| **AutoIt** | .exe (бесплатно) | Только Windows, мощный, нет screenshot |
| **AutoHotkey** | .exe (бесплатно) | Только Windows, скриптовый язык |
| **WinAppDriver** | MSI (может не работать) | Только UWP/WinForms |
| **playwright** | pip install | Только браузеры |

**PyAutoGUI — выбор №1** из-за portable-установки через pip (не требует MSI).

### Известные решения Computer Use (open-source)

1. **Anthropic Computer Use Demo** — GitHub: anthropics/claude-quickstarts/computer-use-demo
   - Docker-контейнер с Linux Desktop + X11/VNC
   - Агент: `gnome-screenshot` → base64 → Claude Vision → `xdotool` (mouse_move, click, key)
   - Ключевые файлы: `tools/computer.py` (85 строк, xdotool обёртка), `tools/run.py` (async shell)
   - Команды xdotool: `xdotool mousemove --sync X Y`, `xdotool click 1` (left), `xdotool key "text"`
   - **Минус:** работает только с Linux в Docker, не с Windows
   - **Плюс:** открытый код — можно скопировать паттерн

2. **Open Interpreter** — pip install open-interpreter
   - Есть режим "computer" (экспериментальный)
   - Использует PyAutoGUI под капотом
   - **Плюс:** работает на Windows через pip

3. **IBM/Run:ai Open Computer Use** — проводник/агент для браузера

### AnyDesk — известная проблема IPC на Linux сервере

При попытке AnyDesk на Linux-сервере **подключиться как клиент** к Windows ПК (коннект на ID) возникает:
- Ошибка: `desk_rt_ipc_error`, "Сессия закончилась неожиданно"
- Причина: внутренняя проблема AnyDesk IPC на Linux, проявляется при P2P-соединении
- Решение: нажать "Повтор" (Retry) несколько раз не помогает — нужно другое средство
- `anydesk 1479300269` (CLI) — AnyDesk принимает ID без пробелов, одной строкой
- PulseAudio fix: `PULSE_SERVER=none` обёртка (см. выше)

### Приоритет решений для AI-управления Windows ПК

1. **PyAutoGUI на Windows** — если можете запустить Python на ПК (через portable python или Telegram-скрипт)
2. **Open Interpreter** — если Python на ПК есть
3. **VNC + xdotool-like** — TightVNC на Windows (нужен рабочий установщик или ZIP)
4. **AnyDesk + VNC Viewer** — как временная мера

## Решение 3: Tailscale + RDP (Рекомендуемый для продакшна)

1. Установить Tailscale на Windows (tailscale.com/download/windows)
2. Установить Tailscale на сервер: `sudo apt install -y tailscale`
3. Войти в один Tailscale-аккаунт на обоих устройствах
4. На Windows включить Remote Desktop (Параметры → Система → Удалённый рабочий стол)
5. На сервере: `tailscale status` → найти IP Windows
6. Подключиться через RDP:
   ```bash
   sudo apt install -y freerdp2-x11
   xfreerdp /v:<IP_WINDOWS> /u:<username> /p:<password> /size:1280x720
   ```
   (Требует X11 — внутри VNC-сессии XFCE)

## 🛑 КРИТИЧЕСКОЕ ПРАВИЛО: Когда остановиться и сменить подход

Из опыта сессии 05.06.2026:

**Симптом:** Вы делаете 3+ попыток починить туннель/прокси/скрипт, и каждый раз возникает новая проблема (copy-paste ошибки, другая файловая система, не тот HTTP метод).

**Правило:** Если для решения нужно соединить 3+ технологии (туннель + прокси + screen + heredoc), и каждая следующая попытка открывает новую ошибку — **это костыль, не решение**. Остановитесь.

**Что делать вместо этого:**
- Предложите пользователю готовое решение (Open Interpreter, Anthropic Computer Use)
- Не пытайтесь собрать велосипед из туннелей и прокси
- Если пользователь говорит "это не то" или "пауза" — полная остановка, переспросите цель

**Пример:** Reverse SSH туннель через Putty + proxy_server.py + screen — технически работает, но:
- Каждый раз при перезапуске возникают проблемы (copy-paste ломает отступы Python)
- Разные файловые системы контейнера и хоста
- Требует ручного запуска Putty каждый раз
- Пользователь должен вводить команды или открывать ссылки — это не "работает само"

**Альтернативы, которые стоит предлагать:**
1. **Open Interpreter** — `pip install open-interpreter` на Windows ПК. Встроенный Computer Use режим.
2. **Anthropic Computer Use Demo** — готовый Docker-образ с xdotool. Но только для Linux.
3. **Локальный PyAutoGUI скрипт** на ПК, без туннелей — через Telegram-команды или MCP.

## Решение 4: Reverse SSH туннель через Putty (РФ, когда QUIC/UDP заблокирован)

Когда Windows ПК в России, а сервер в Европе — Cloudflare/QUIC туннели не работают (блокировка UDP в РФ). Ngrok требует регистрацию. **Reverse SSH через Putty — единственный рабочий вариант.**

### Принцип работы

```
Windows ПК (РФ, за VPN)  ─→  Сервер (Европа, 91.132.57.16)
      │                              │
      ▼                              ▼
  putty.exe                      Hermes Agent
  windows_agent.py               (управляет через
  (PyAutoGUI HTTP сервер)         Putty-команды)
```

Putty создаёт Reverse SSH tunnel: `сервер:15556` → `localhost:5556` (PC-агент).

### Настройка Putty (однократно)

1. Session: IP сервера, порт 22
2. Connection → SSH → Tunnels:
   - Source port: `15556` (любой свободный на сервере)
   - Destination: `localhost:5556` (порт windows_agent.py)
   - Type: **Remote** (а не Local!)
   - Add
3. Back to Session → Save (например "Hermes Tunnel")
4. Open — логин по паролю

### Запуск PC-агента на Windows

```powershell
# 1. Установить библиотеки
pip install pyautogui pillow

# 2. Создать скрипт (см. ниже) и запустить
python windows_agent.py
```

### Скрипт windows_agent.py

```python
import http.server, json, base64, io, pyautogui
from PIL import Image

class AgentHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/ping':
            self.reply({'ok': True})
        elif self.path == '/screenshot':
            img = pyautogui.screenshot()
            buf = io.BytesIO()
            img.save(buf, format='PNG')
            self.reply({'ok': True, 'width': img.width, 'height': img.height,
                       'data': base64.b64encode(buf.getvalue()).decode()})
        elif self.path.startswith('/click/'):
            _, x, y = self.path.split('/')
            pyautogui.click(int(x), int(y))
            self.reply({'ok': True})
        elif self.path.startswith('/move/'):
            _, x, y = self.path.split('/')
            pyautogui.moveTo(int(x), int(y))
            self.reply({'ok': True})
        elif self.path.startswith('/type/'):
            import urllib.parse
            text = urllib.parse.unquote(self.path.split('/type/',1)[1])
            pyautogui.typewrite(text, interval=0.01)
            self.reply({'ok': True, 'typed': text})
        elif self.path.startswith('/key/'):
            pyautogui.press(self.path.split('/key/',1)[1])
            self.reply({'ok': True})
        else: self.reply({'error': 'unknown'}, 404)

    def reply(self, data, code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

http.server.HTTPServer(('0.0.0.0', 5556), AgentHandler).serve_forever()
```

### Получение скриншота (команда через Putty)

После того как **оба окна открыты** (Putty + windows_agent.py):

```bash
# На сервере (в Putty):
python3 -c "
import socket, base64, json, time
s=socket.socket()
s.settimeout(30)
s.connect(('127.0.0.1', 15556))
s.sendall(b'GET /screenshot HTTP/1.0\r\nHost: localhost\r\n\r\n')
time.sleep(2)
resp=b''
while True:
    try:
        c=s.recv(65536)
        if not c: break
        resp+=c
    except: break
body=resp.split(b'\r\n\r\n',1)[1]
d=json.loads(body.decode())
if d.get('ok'):
    open('/root/screen.png','wb').write(base64.b64decode(d['data']))
    print(f'OK saved /root/screen.png ({len(d[\"data\"])} bytes)')
else:
    print(f'FAIL: {d}')
"
```

### Критическое ограничение Reverse SSH через Putty

**⚠️ Tunnel binds только к loopback сервера (`127.0.0.1:15556`)**.
Это значит:
- Доступ к туннелю есть **только из того SSH-сессии**, в которой он создан
- Внешние процессы на сервере (демоны, cron, web-серверы) НЕ могут обратиться к `127.0.0.1:15556`
- Все команды управления ПК должны выполняться **вручную через Putty-терминал**
- **Hermes не может напрямую** обращаться к агенту на Windows — может только объяснить пользователю что написать в Putty

**Решения для автоматизации:**
1. **sshd config** `GatewayPorts clientspecified` — позволяет туннелю слушать на `0.0.0.0` (нужен рестарт sshd)
2. **SOCKS proxy** через Putty (Dynamic tunnel) + прокси-демон на сервере
3. **autossh** на сервере — обратное подключение к Windows через SSH Reverse tunnel

### Когда использовать Reverse SSH Putty

✅ **Когда надо:** РФ, Cloudflare/QUIC не работает, Ngrok требует регистрацию, Bore порты заблокированы  
❌ **Не использовать:** если есть возможность Cloudflare Tunnel (он дешевле/проще), Tailscale (идеал)

### Cравнение методов туннелирования для РФ

| Метод | Работает? | Причина |
|---|---|---|
| **Cloudflare Tunnel** | ❌ | QUIC/UDP блокируется РФ |
| **Ngrok** | ❌ | Требует аккаунт + authtoken |
| **Bore (свой сервер)** | ❌ | Порт 7835 заблокирован хостингом |
| **Custom TCP tunnel** | ⚠️ | Работает, но серверная часть ломается |
| **Reverse SSH (Putty)** | ✅ | Через порт 22 (всегда открыт) |

## Решение 5: WinRM (Только терминал)

1. На Windows (PowerShell Admin):
   ```powershell
   Enable-PSRemoting -Force
   Set-Item WSMan:\\localhost\\Client\\TrustedHosts -Value "*" -Force
   ```
2. На сервере: `pip install pywinrm`
3. Подключаться через Python:
   ```python
   import winrm
   session = winrm.Session('IP_ПК', auth=('username', 'password'))
   result = session.run_cmd('ipconfig')
   print(result.std_out.decode())
   ```

## Решение 6: noVNC — веб-доступ к GUI сервера через браузер

Когда нужно быстро дать агенту GUI на сервере без установки VNC-клиента на Windows ПК.

```bash
# 1. Установить GUI + noVNC (если ещё не установлены)
sudo apt install -y xfce4 xfce4-goodies tigervnc-standalone-server novnc

# 2. Настроить пароль VNC
mkdir -p ~/.vnc
echo "password" | vncpasswd -f > ~/.vnc/passwd
chmod 600 ~/.vnc/passwd

# 3. Запустить VNC сервер на :1
vncserver -localhost no -geometry 1280x720 -depth 24 :1

# 4. Запустить websockify (WebSocket → VNC)
websockify --web /usr/share/novnc/ 6080 localhost:5901 &

# 5. Прокинуть через Cloudflare Tunnel (HTTP)
cloudflared tunnel --url http://localhost:6080 &

# 6. URL для пользователя: https://<tunnel-url>/vnc.html
# Пароль VNC: заданный в шаге 2

# 7. Внутри GUI запустить AnyDesk/RustDesk
export DISPLAY=:1
anydesk &
```

**Важно:** noVNC даёт доступ к GUI сервера (не Windows). Чтобы управлять Windows ПК — запусти AnyDesk/RustDesk ВНУТРИ этого GUI и подключайся к ПК оттуда.

## Hosting-архитектура сервера (acetennis.ru / 91.132.57.16)

**Критическое открытие (05.06.2026):** Внешний reverse proxy на хостинге форсирует HTTPS.

- HTTP (порт 80) → **308 Permanent Redirect** на HTTPS
- HTTPS → самоподписанный сертификат (Caddy или аналогичный reverse proxy)
- `ERR_SSL_PROTOCOL_ERROR` в браузере пользователя из-за самоподписанного сертификата
- Порт 443 в контейнере не виден — HTTPS обслуживается на уровне хостинга
- Пользователь **не может открыть http://91.132.57.16/path** напрямую — любой URL редиректится на HTTPS
- Даже `http://` в адресной строке браузера → Chrome сам редиректит на `https://`

**Последствия для доставки файлов:**
- APK файл через acetennis.ru/apk/ не отдаётся — HTTP → HTTPS → ERR_SSL
- Отдельные HTTP-серверы на портах >1024 (8088, 9999) блокируются провайдером
- **Единственный рабочий путь доставки:** Telegram Bot API (`send_message` + `MEDIA:`)

### Домены пользователя для файлового хостинга

#### gptconnect.tw1.ru (Timeweb, WordPress)
- Доступ: admin / a6b7q3lk
- WordPress блокирует загрузку .apk через REST API ("not allowed to upload this file type")
- WordPress при async-upload через admin даёт 302, но файл не появляется
- Решение: загрузить через панель Timeweb (FTP или файловый менеджер хостинга)
- Альтернатива: переименовать .apk → .zip (WordPress пропустит), но пользователь должен распаковать

## Два режима управления Windows ПК

Пользователь ясно сформулировал два режима работы, которые агент должен поддерживать:

| Режим | Описание | Для кого |
|---|---|---|
| **Командная строка** | Агент работает через shell/терминал. Быстро, мало запросов к API (1-2 вызова). Агент знает точные команды. | **Удобно агенту** — минимум накладных расходов |
| **Визуальный (Computer Use)** | Агент делает скриншот → vision модель смотрит → агент решает куда кликнуть → PyAutoGUI двигает мышь. Медленнее (каждый скриншот = vision запрос), но **наглядно для пользователя**. | **Удобно пользователю** — видит что делает агент |

**Алгоритм работы визуального режима:**
1. Сделать скриншот (PyAutoGUI / PIL)
2. Отправить изображение vision-модели
3. Получить анализ: "Вот кнопка X в координатах (300, 450)"
4. Вызвать `pyautogui.click(300, 450)`
5. Сделать новый скриншот — проверить результат
6. Старые скриншоты автоматически удалять (временные файлы)

**Когда выбирать какой режим:**
- **Командная строка** — типовые операции (открыть программу по имени, запустить скрипт, установить пакет)
- **Визуальный** — интерфейсные действия (нажать на кнопку в программе, заполнить форму, работа с браузером, Excel/Word где нужно видеть раскладку)
- **Гибрид** — начать с командной строки, переключиться на визуальный когда нужно "увидеть" результат

**Сравнение режимов по характеристикам:**

| Характеристика | Командная строка | Визуальный |
|---|---|---|
| Скорость | **Быстро** — знает точные команды | **Медленнее** — скриншот + vision |
| Запросов к API | **Мало** — 1-2 вызова | **Много** — каждый скриншот = vision |
| Точность | Может "ослепнуть" — не видит что на экране | **Точнее** — видит куда тыкает |
| Автономность | Полная — работает сам | Требует vision-модели (DeepSeek Vision, Claude Vision) |

**Очистка старых скриншотов:** при визуальном режиме каждый новый скриншот заменяет предыдущий. Использовать один файл: всегда сохранять в `/tmp/screen.png`, перезаписывая.

## Полный визуальный control loop (Hermes → PC)

После установки Proxy-сервера (порт 9999) и Reverse SSH туннеля, Hermes может управлять Windows ПК **автономно и визуально**:

1. `browser_navigate(url="http://91.132.57.16:9999/screenshot")` — получить скриншот
2. `browser_vision(question="Опиши экран, назови координаты")` — проанализировать
3. `browser_navigate(url="http://91.132.57.16:9999/click?x=300&y=500")` — кликнуть
4. Повторить

**Критические особенности:**
- `windows_agent.py` принимает click/move/type/key/hotkey **только через POST** (JSON body)
- Прокси-сервер на :9999 конвертирует GET-запросы в POST для совместимости
- PyAutoGUI press('win') / hotkey('win') могут не открывать Пуск — используй `Win+R` или клик по поиску
- Контейнер и хост имеют разные /opt/data — файлы не пересекаются

## Приложение: Проверка состояния после настройки

```bash
# Проверить что VNC работает
ps aux | grep vnc | grep -v grep

# Проверить AnyDesk внутри GUI
export DISPLAY=:1 && anydesk --get-id

# Проверить RustDesk relay
ps aux | grep hbb | grep -v grep

# Проверить доступность портов
ss -tlnp | grep -E "5901|21116|21117|21118|21119"
```
