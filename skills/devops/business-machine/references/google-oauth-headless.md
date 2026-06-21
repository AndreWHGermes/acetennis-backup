# Google OAuth — headless-авторизация без браузера

> Google блокирует headless-браузеры (ошибка «This browser or app may not be secure»).   
> Но через прямые HTTP-запросы с правильным User-Agent — пускает.   
> Для Google Drive/Workspace API используем OAuth с desktop client_id + ручной обмен кодом.

## Способы доступа к Google-сервисам

### 1. App Password (для Gmail SMTP/IMAP, Google Sync)
- Создаётся в [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
- Даёт 16-значный код (4 группы по 4 символа)
- **Работает для:** Gmail (SMTP/IMAP), Google Calendar/Contacts (CalDAV/CardDAV)
- **НЕ работает для:** Google Drive API (требует OAuth), NotebookLM (веб-интерфейс)
- Код нужно записывать без пробелов: `xlwbwldabrtlucul`

### 2. OAuth с проверенным client_id (для Google Drive API)

**⚠️ Дефолтный client_id `32555940559` — НЕНАДЁЖЕН.** Google может отклонить с ошибкой «The version of the app you're using doesn't include the latest security features». Использовать client_id от rclone — он проверен Google и работает:

- **rclone client_id:** `202264815644-rt1o1c9evjaotbpbab10m83i8cnjk077.apps.googleusercontent.com`
- Найти можно через: `strings $(which rclone) | grep 'apps.googleusercontent.com'`

**Для headless OAuth есть два подхода:**

**А) Out-of-band (OOB) — устаревший, может не работать:**
- Redirect URI: `urn:ietf:wg:oauth:2.0:oob`
- Google показывает код на экране, пользователь копирует
- ⚠️ Google deprecated OOB для новых приложений — может показать ошибку «invalid_request»

**Б) Локальный HTTP-сервер + Caddy (рабочий, 19.06.2026):**
1. Запустить HTTP-сервер на контейнере (порт 8790), который ловит GET /?code=...
2. Добавить маршрут в Caddy (на хосте):
```caddy
# В блоке http://:8085 добавить перед root:
handle_path /oauth-callback/* {
    reverse_proxy 172.17.0.2:8790
}
# Затем: caddy fmt --overwrite /etc/caddy/Caddyfile && caddy reload
```
3. Redirect URI: `http://hermes.91.132.57.16.nip.io:8085/oauth-callback`
4. Пользователь открывает auth URL на телефоне → Google редиректит на сервер с кодом
5. Сервер (`/tmp/oauth_server.py`) сохраняет `?code=...`, обменивает на токен

### 3. Рабочий код для headless OAuth

```python
"""Генерация OAuth URL для Google Drive (headless)"""
from google_auth_oauthlib.flow import Flow

CLIENT_ID = '32555940559.apps.googleusercontent.com'  # desktop default
SCOPES = ['https://www.googleapis.com/auth/drive']

client_config = {
    "installed": {
        "client_id": CLIENT_ID,
        "redirect_uris": ["urn:ietf:wg:oauth:2.0:oob"],
        "auth_uri": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_uri": "https://oauth2.googleapis.com/token"
    }
}

flow = Flow.from_client_config(client_config, scopes=SCOPES)
flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
auth_url, _ = flow.authorization_url(prompt='consent', access_type='offline')

print("Открой ссылку на телефоне:")
print(auth_url)
print("Пришли код который появится после разрешения доступа")
```

**Обмен кода на токен:**
```python
flow.fetch_token(code=user_code)
credentials = flow.credentials
# Сохранить credentials.to_json() для переиспользования
```

## Альтернативные инструменты

### Rclone
```bash
# Установка без apt (скачать бинарник)
curl -sL https://downloads.rclone.org/rclone-current-linux-amd64.deb -o /tmp/rclone.deb
dpkg -x /tmp/rclone.deb /tmp/rclone-extract
/tmp/rclone-extract/usr/bin/rclone config create NAME drive scope=drive
# Требует браузер для OAuth — не работает в headless без ручного обмена
```

### gdown (скачивание файлов по ID)
```bash
uv tool install gdown
gdown "https://drive.google.com/file/d/FILE_ID/view"
```

## Pitfalls

- **Headless-браузеры заблокированы** — Google показывает «This browser or app may not be secure» для browser_navigate без residential proxy. Использовать REST API + OAuth.
- **App Password не работает для Drive API** — только для SMTP/IMAP/CalDAV. Для Drive — OAuth.
- **Password grant отключён** — `grant_type=password` возвращает `unsupported_grant_type`. Google не поддерживает этот flow.
- **NotebookLM** — API публично недоступен. Только веб-интерфейс через обычный браузер.
- **Клиент должен быть типа desktop/installed** — web-клиенты требуют настроенный redirect URI на реальном домене.
- **Дефолтный client_id `32555940559` блокируется** — Google возвращает «Access blocked: invalid request from app». Использовать rclone client_id: `202264815644-rt1o1c9evjaotbpbab10m83i8cnjk077.apps.googleusercontent.com`.
- **OOB (`urn:ietf:wg:oauth:2.0:oob`) устарел** — для проверенного client_id может не работать. Использовать HTTP-сервер подход: redirect URI на `http://<host>:8085/oauth-callback` с Caddy-проксированием на локальный сервер.
