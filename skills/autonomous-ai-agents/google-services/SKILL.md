---
name: google-services
description: Google Services для агентов — рабочий аккаунт magilanss80@gmail.com с доступом к Gmail, Google Drive, Google Calendar через OAuth 2.0
triggers:
  - "напиши письмо"
  - "отправь email"
  - "проверь почту"
  - "поищи файл на диске"
  - "посмотри календарь"
  - "создай событие"
  - "google drive"
  - "gmail"
  - "google calendar"
  - "создай документ"
  - "создай таблицу"
  - "google docs"
  - "google sheets"
  - "сделай excel"
  - "сделай word"
---

# Google Services для AI-агентов

> **Источник доступа:** навык `agent-web-authentication` (Слой 1 — Google OAuth 2.0). Процесс настройки описан там.
> **Инструмент:** `/opt/data/tools/google-tools.py` — единый CLI для всех операций.

## 🔑 Учётные данные

**Рабочий аккаунт:** magilanss80@gmail.com (Магеллан — вспомогательный аккаунт Андрея)
**Тип доступа:** OAuth 2.0, Desktop App, refresh token (вечный)
**Файлы:**
- `/opt/data/state/google_oauth.json` — client_id + client_secret
- `/opt/data/state/google_token.json` — access + refresh token (auto-refresh)

## 📦 Инструмент

Используй `/opt/data/tools/google-tools.py` для всех операций. Полная таблица команд: `references/google-tools-commands.md`

### Gmail
```bash
# Последние письма
python3 /opt/data/tools/google-tools.py gmail --action list --limit 5

# Отправить письмо
python3 /opt/data/tools/google-tools.py gmail --action send --to user@example.com --subject "Тема" --body "Текст письма"

# Прочитать письмо по ID
python3 /opt/data/tools/google-tools.py gmail --action read --id <message_id>
```

### Google Drive
```bash
# Список файлов
python3 /opt/data/tools/google-tools.py drive --action list --limit 10

# Загрузить файл
python3 /opt/data/tools/google-tools.py drive --action upload --file /path/to/file

# Скачать файл/экспортировать Docs/Sheets
python3 /opt/data/tools/google-tools.py drive --action download --id <file_id>

# Прочитать файл (показать содержимое)
python3 /opt/data/tools/google-tools.py drive --action read --id <file_id>
```

### Google Calendar
```bash
# Ближайшие события
python3 /opt/data/tools/google-tools.py calendar --action list --limit 5

# Создать событие
python3 /opt/data/tools/google-tools.py calendar --action create --summary "Встреча" --date "2026-06-25"
```

### Google Docs
```bash
# Создать документ (файл создаётся на диске всегда, для записи контента нужен Docs API)
python3 /opt/data/tools/google-tools.py docs --action create --name "КП клиенту" --content "Текст документа..."

# Прочитать документ (экспорт в plain text)
python3 /opt/data/tools/google-tools.py docs --action read --id <doc_id>
```

### Google Sheets
```bash
# Создать таблицу (файл создаётся всегда, для записи данных нужен Sheets API)
python3 /opt/data/tools/google-tools.py sheets --action create --name "Прайс" --rows "Товар,Цена;Лестница,150000"

# Прочитать данные
python3 /opt/data/tools/google-tools.py sheets --action values --id <sheet_id>

# Обновить данные
python3 /opt/data/tools/google-tools.py sheets --action update --id <sheet_id> --rows "A,1;B,2" --range "A1"
```

### Статус
```bash
# Проверить все сервисы
python3 /opt/data/tools/google-tools.py status
```

## ✅ Доступные сервисы

| Сервис | Статус | Описание |
|---|---|---|
| 📧 Gmail | ✅ Работает | Чтение/отправка/поиск |
| 📁 Google Drive | ✅ Работает | Чтение/загрузка/скачивание |
| 📄 Google Docs | ✅ Создание и чтение | Файл создаётся на диске всегда. Для записи контента нужен `--content` когда Docs API включён |
| 📊 Google Sheets | ✅ Работает (2 способа) | Создание/чтение через google-tools.py ИЛИ raw HTTP API |
| 📅 Calendar | ✅ Работает | Просмотр/создание событий |
| 🖼️ Photos | ❌ Блокирован | Google не даёт Desktop app доступ к Photos (даже в Production) |

## 🆕 Raw HTTP API для Sheets (без google-auth модуля)

Когда `google-auth` модуль не установлен (частый случай в контейнере Hermes), google-tools.py не работает.
**Решения:** Используй stdlib `urllib.request` для прямого обращения к Google Sheets API через OAuth refresh.

### Шаг 1: Обновить access token

```python
import json, urllib.request, urllib.parse

with open('/opt/data/state/google_token.json') as f:
    token_data = json.load(f)
with open('/opt/data/state/google_oauth.json') as f:
    oauth_data = json.load(f)['installed']

# Refresh token
data = urllib.parse.urlencode({
    'client_id': oauth_data['client_id'],
    'client_secret': oauth_data['client_secret'],
    'refresh_token': token_data['refresh_token'],
    'grant_type': 'refresh_token',
}).encode()
req = urllib.request.Request(
    oauth_data['token_uri'], data=data,
    headers={'Content-Type': 'application/x-www-form-urlencoded'},
)
result = json.loads(urllib.request.urlopen(req).read())
access_token = result['access_token']

# Save new token (optional)
token_data['token'] = access_token
with open('/opt/data/state/google_token.json', 'w') as f:
    json.dump(token_data, f, indent=2)
```

### Шаг 2: Читать Google Sheets

```python
from urllib.parse import quote

SHEET_ID = "13ZQuN547mXROIsQAHW58N6Z9E36usTnatE0lq3t2eGg"
SHEET_NAME = "Cебес-20260518"

url = f"https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/{quote(SHEET_NAME)}?majorDimension=ROWS"
req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token}"})
resp = urllib.request.urlopen(req)
data = json.loads(resp.read())

values = data["values"]  # [[header1, header2], [row1col1, row1col2], ...]
```

### Шаг 3: Писать в Google Sheets

```python
url = f"https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/{quote('A1:B2')}?valueInputOption=USER_ENTERED"
body = json.dumps({
    "values": [["Header1", "Header2"], ["Value1", "Value2"]]
}).encode()
req = urllib.request.Request(url, data=body,
    headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"},
    method="PUT"
)
resp = urllib.request.urlopen(req)
```

**Внимание:** PUT полностью перезаписывает диапазон. Для частичного обновления используй `method="PATCH"` и запрос к `.../values/{range}?valueInputOption=USER_ENTERED`.

## 👥 Какие агенты имеют доступ

Google-доступ прописан в SOUL.md следующих агентов:

| Агент | Gmail | Drive | Docs | Sheets |
|---|---|---|---|---|
| 🤵 Бизнес Ассистент | ✅ | ✅ | ✅ | ✅ |
| ✍️ Copywriter | ✅ | ✅ | ✅ | — |
| 🔬 RLM Analyst | — | ✅ | ✅ | ✅ |
| 🔍 Scout | ✅ | ✅ | ✅ | — |
| 📈 Growth Agent | — | ✅ | ✅ | ✅ |
| 📜 Keeper | — | ✅ | — | — |
| 👨‍💻 Chief Programmer | — | ✅ | — | — |
| 🧩 Synthesizer | — | ✅ | — | — |

При необходимости — загрузи этот навык (`skill_view('google-services')`) и используй google-tools.py.

## ⚠️ Pitfalls

- **Sheets --rows формат:** строки через `;`, ячейки через `,` (пример: `"h1,h2;v1,v2"`)
- **Sheets --range для чтения:** по умолчанию `A1` (только 1 ячейка). Всегда указывай `--range "A1:C10"` для всех данных
- **Docs/Sheets создание:** файл создаётся на диске всегда, но для записи содержимого нужны отдельно включённые Docs API и Sheets API
- **Photos:** не работает для Desktop app OAuth — не пытаться
- **Требуется google-auth модуль**: `google-tools.py` импортирует `from google.oauth2.credentials import Credentials`. Если модуль не установлен — `ModuleNotFoundError: No module named 'google'`. Установка: `pip install google-auth google-auth-oauthlib google-api-python-client`. Без модуля инструмент неработоспособен.
- **OAuth токен протухает**: Проверено 29.06.2026 — токен просрочен с 25.06.2026 (4 дня). Refresh token есть, но автообновление не срабатывает если модуль не установлен. Проверяй `expiry` в `/opt/data/state/google_token.json` перед использованием.
- **Raw HTTP API работает без google-auth**: Если модуль не установлен — не паникуй. Refresh token + urllib.request + Google Sheets API v4 работают напрямую через stdlib Python. См. раздел «Raw HTTP API для Sheets» выше. Это НЕ требует установки дополнительных пакетов.

## ⚠️ Ограничения

- Refresh token живёт вечно, пока пользователь не отзовёт
- API лимиты: Gmail — 250 запросов/сек, Drive — 1000 запросов/сек
- Только аккаунт magilanss80 (не anres87)
- Photos НЕ работает — не пытаться использовать
- Для регистрации на сторонних сайтах Google OAuth не поможет (нужен ПК-агент)
