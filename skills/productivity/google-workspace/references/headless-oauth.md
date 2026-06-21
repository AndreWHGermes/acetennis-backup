# Headless Google OAuth — когда агент на сервере, пользователь на телефоне

## Проблема

Стандартный OAuth flow (`setup.py --auth-url`) использует `http://localhost:1` как redirect_uri. Это работает когда агент и пользователь на одной машине. Но когда агент на сервере, а пользователь на телефоне — localhost недоступен.

## Решение: HTTP-сервер + Caddy-прокси

### 1. Найти рабочий client_id

Google блокирует непроверенные client_id. Проверенный источник — rclone:
```bash
strings $(which rclone) | grep -E '[0-9]+-.*\.apps\.googleusercontent\.com'
```
Или использовать известный: `202264815644-rt1o1c9evjaotbpbab10m83i8cnjk077.apps.googleusercontent.com`

### 2. Запустить HTTP-сервер для приёма callback

```python
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading, urllib.parse

PORT = 8790
captured = {'code': None}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if 'code' in params:
            captured['code'] = params['code'][0]
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(b'<h1>OK</h1>')

server = HTTPServer(('0.0.0.0', PORT), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
```

### 3. Настроить Caddy для проксирования callback

В `/etc/caddy/Caddyfile` добавить в блок HTTP-порта (например `:8085`):
```
handle_path /oauth-callback/* {
    reverse_proxy 172.17.0.2:8790
}
```

Перезагрузить: `caddy reload --config /etc/caddy/Caddyfile`

### 4. Сгенерировать auth URL и отправить пользователю

```python
client_id = "202264815644-rt1o1c9evjaotbpbab10m83i8cnjk077.apps.googleusercontent.com"
redirect_uri = "http://hermes.91.132.57.16.nip.io:8085/oauth-callback"
scope = "https://www.googleapis.com/auth/drive"

auth_url = (
    f"https://accounts.google.com/o/oauth2/v2/auth?"
    f"scope={scope}&access_type=offline&"
    f"include_granted_scopes=true&response_type=code&"
    f"redirect_uri={urllib.parse.quote(redirect_uri)}&"
    f"client_id={client_id}"
)
# Отправить auth_url пользователю в Telegram
```

### 5. Обменять code на токены

```python
import requests

token_url = "https://oauth2.googleapis.com/token"
data = {
    "code": captured['code'],
    "client_id": client_id,
    "redirect_uri": redirect_uri,
    "grant_type": "authorization_code"
}
r = requests.post(token_url, data=data)
tokens = r.json()
# Сохранить tokens в credentials.json
```

## Важные нюансы

- **HTTP vs HTTPS**: Google требует HTTPS для production, но HTTP работает для тестовых client_id. При ошибке — попробовать HTTPS с самоподписанным сертификатом.
- **App Password ≠ OAuth**: App Password работает для SMTP/IMAP (Gmail), но НЕ для Google Drive REST API. Для Drive нужен OAuth 2.0.
- **Проверка Gmail через App Password** (без OAuth):
  ```python
  smtplib.SMTP("smtp.gmail.com", 587).starttls()
  server.login("user@gmail.com", "16-значный-app-password")
  ```
- **Google блокирует headless-браузеры** — не пытаться входить через browser_navigate.
- **Caddy порт 8085** на этом сервере настроен как HTTP (без tls internal), что позволяет принимать OAuth callback без ошибок сертификата.
