---
name: agent-web-authentication
description: "Дать ИИ-агенту (Hermes) полный доступ к внешним веб-сервисам — Google (Gmail/Drive/Photos), регистрация на сторонних сайтах, преодоление WAF/CAPTCHA/SMS-барьеров. 3-слойная архитектура: OAuth API → PC Agent Browser Bridge → Proxy + Stealth + CAPTCHA solving."
tags:
  - authentication
  - oauth
  - google
  - captcha-bypass
  - residential-proxy
  - pc-agent-bridge
  - identity
triggers:
  - user wants to give google account access to agent
  - agent needs to register on a web service
  - agent needs to access gmail/drive/photos
  - user asks "how to give AI agent internet identity"
  - huggingface / cloudflare / waf block agent
  - agent needs captcha solving capability
---

# Agent Web Authentication

## Проблема

Агент, работающий на VPS/датацентре, имеет **3 барьера** для внешнего мира:

| Уровень | Барьер | Пример |
|---------|--------|--------|
| **Сеть** | WAF (CloudFront/Cloudflare) блокируют IP-диапазоны датацентров | HTTP 403 от huggingface.co, Google Search |
| **Браузер** | reCAPTCHA v2/v3 детектит headless Chrome без мыши, touch-событий, реального User-Agent | "Select all squares with buckets" |
| **Идентификация** | Сервисы требуют SMS/phone verification | GitHub, Telegram, и т.д. |

## Workflow (общение с пользователем)

При выполнении задачи использовать паттерн:
1. **Объяснить** что будешь делать — кратко, 1-2 предложения
2. **Сделать** свою часть (настроить, запустить скрипт, сохранить)
3. **Сказать** когда нужен пользователь — чёткая инструкция что нажать/куда перейти

Не перекладывать выбор на пользователя. Не спрашивать разрешения на каждый шаг.
Если что-то не работает — сразу предлагать альтернативу, не ждать.

## 3-слойная архитектура

```
┌──────────────────────────────────────────────────────┐
│             СЛОЙ 3 — Резервный канал                  │
│  Stealth Browser + Residential Proxy + 2captcha       │
│  (для полной самостоятельности, платный)              │
├──────────────────────────────────────────────────────┤
│             СЛОЙ 2 — PC Agent Browser Bridge           │
│  @GermrsPC_bot на Windows с реальным браузером        │
│  (регистрация на сайтах через домашний IP)            │
├──────────────────────────────────────────────────────┤
│             СЛОЙ 1 — Google OAuth 2.0 (API)            │
│  Gmail / Drive / Photos — без браузера,               │
│  через Google API с refresh token                     │
└──────────────────────────────────────────────────────┘
```

---

## Слой 1 — Google OAuth 2.0 (API-доступ)

### Цель
Дать агенту доступ к Gmail (читать/отправлять), Google Drive (читать/создавать/редактировать), Google Photos (читать/загружать) — через Google API, без браузера.

### Архитектура
- OAuth 2.0 **Desktop App** flow (не Web, не Android)
- Refresh token → живёт вечно, пока пользователь не отзовёт
- Все API-вызовы — через HTTPS (WAF не блокирует)

### Setup (1 раз)

**Что делает пользователь** (3-5 мин):
1. Открывает https://console.cloud.google.com/projectcreate → название `Hermes Agent` → Create
2. Включает API: **Gmail API**, **Google Drive API**, **Google Photos Library API**, **Google Calendar API**, **Google Docs API**, **Google Sheets API**
3. https://console.cloud.google.com/apis/credentials → Create Credentials → OAuth Client ID → Desktop App → Download JSON
4. Скидывает JSON файл агенту
5. **Перед авторизацией** — добавить себя в Test Users:
   https://console.cloud.google.com/apis/credentials/consent → Test users → Add Users → свой email
   (иначе Google выдаёт 403 "app not verified")

**Если проект уже создан** — см. `references/google-cloud-console-existing-project.md`

**Что делает агент**:
1. Сохраняет `client_secret_*.json` как `/opt/data/state/google_oauth.json`
2. Запускает OAuth flow скриптом `scripts/google-oauth-flow.py`:
   - Запускает: `python3 scripts/google-oauth-flow.py`
   - Генерирует ссылку для пользователя (обязательно с `redirect_uri = "urn:ietf:wg:oauth:2.0:oob"`)
   - Пользователь открывает → Allow → получает код
   - Агент запускает: `python3 scripts/google-oauth-flow.py --exchange`
   - Пользователь вводит код → агент сохраняет refresh token
3. Refresh token сохраняется в `/opt/data/state/google_token.json`
4. После получения токена — проверить через тестовый API-запрос.
   Если ошибка "API has not been used / disabled" — сказать пользователю включить API в Google Cloud Console по ссылке из ошибки.

### Структура токенов
```json
{
  "client_id": "...",
  "client_secret": "...",
  "refresh_token": "...",
  "scopes": [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/photoslibrary"
  ]
}
```

### Доступные инструменты после настройки

После получения refresh token используй **единый инструмент** `google-tools.py`:

```bash
# Проверка статуса всех сервисов
python3 /opt/data/tools/google-tools.py status

# Чтение почты
python3 /opt/data/tools/google-tools.py gmail --action list --limit 5

# Отправка письма
python3 /opt/data/tools/google-tools.py gmail --action send --to user@ex.com --subject "Hi" --body "Text"

# Файлы на диске
python3 /opt/data/tools/google-tools.py drive --action list --limit 10

# Загрузить файл
python3 /opt/data/tools/google-tools.py drive --action upload --file /opt/data/report.pdf

# Календарь
python3 /opt/data/tools/google-tools.py calendar --action list --limit 5
```

> Полное описание команд: `references/google-tools-guide.md`

**Для агентов системы** — создан навык `google-services`, который можно загрузить через `skill_view('google-services')`. В SOUL.md агентов Keeper, Chief Programmer, Synthesizer прописан прямой доступ к `google-tools.py`.

### Pitfalls (Google OAuth)

- **Refresh token expires?** — Google refresh tokens бессрочны, если не отозваны пользователем и не было 2+ недель неактивности
- **Scope expansion** — если нужен новый scope (например, YouTube), нужно перевыпустить OAuth flow
- **Rate limits** — Gmail ~1 request/second per user. Для массовых операций — exponential backoff
- **Sensitive scopes** — Gmail и Photos — чувствительные скоупы, Google может запросить Verification для продакшна. Для Desktop app (тестирование) Verification не нужен до 100 пользователей
- **redirect_uri обязателен** — без `flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"` Google выдаёт 400 "Missing required parameter: redirect_uri". У OOB flow код показывается прямо на странице браузера
- **403 access_denied / App not verified** — приложение в режиме Testing. Решение: Consent Screen → Test users → Add Users (email пользователя)
- **"API has not been used" после успешного OAuth** — это **не ошибка OAuth**, токен получен. Просто API не включён в проекте. Пользователь открывает ссылку из ошибки и нажимает Enable
- **prompt=consent обязателен** — без него Google может не выдать refresh token (только access token, который живёт 1 час)
- **write_file tool может искажать переменные** — при записи скриптов Python с длинными именами переменных, tool может их обрезать/склеивать. Всегда проверять файл через read_file после write_file
- **Auth code expires quickly** — OAuth-коды живут ~5-10 минут. После получения от пользователя обменивать сразу. Если юзер задерживается — генерировать новую ссылку
- **Scope change warning crashes exchange** — когда Google возвращает token с другим набором scopes (например, отклонил Calendar), `flow.fetch_token()` кидает Warning. Оборачивать в `try/except Warning`, иначе токен не сохранится
- **Photos API требует Production mode** — даже когда `photoslibrary` scope есть в токене и API включён, Google Photos может возвращать "insufficient authentication scopes" для приложений в Testing-режиме. Решение: Consent Screen → Publishing status → Publish App. После публикации — перевыпустить OAuth flow
- **⚠️ Photos API может не работать ДАЖЕ в Production** — установленный факт: Desktop App OAuth client не получает доступ к Google Photos Library API даже после публикации приложения, включения API и подтверждения scopes в access token. Google внутренне блокирует Desktop app тип для Photos. Это **ограничение платформы**, не баг. Единственный способ получить Photos — Web application OAuth client type (требует публичного домена с HTTPS). Для агента Photos = не работает, не пытаться
- **google-tools.py — основной инструмент** — после настройки OAuth используй `python3 /opt/data/tools/google-tools.py` для всех операций (status/gmail/drive/calendar). Не пиши сырые API-запросы сам
- **skill google-services** — для агентов создан отдельный навык с описанием Google-доступа. Агенты могут загрузить через `skill_view('google-services')`
- **Docs/Sheets API — создание vs запись** — файлы Google Docs и Sheets создаются через Google Drive API (всегда работает с scope `drive.file`). Но для записи содержимого (`--content`, `--rows`) нужны `docs.googleapis.com` и `sheets.googleapis.com` — отдельные API, которые надо включать в проекте. Без них файл создаётся пустой, контент не записывается. Пользователь получает ссылку на файл и может наполнить его через веб-интерфейс

---

## Слой 2 — PC Agent Browser Bridge

### Цель
Агент может регистрироваться на любом сайте, используя **реальный браузер на Windows-ПК** пользователя — с домашним IP, нормальным User-Agent, без WAF-блокировок.

### Архитектура
```
Hermes (VPS)                @GermrsPC_bot (Windows, home IP)
    │                              │
    │  Task + instructions         │
    ├─────────────────────────────►│
    │                              ├──► Open Chrome
    │                              ├──► Navigate to service
    │                              ├──► Click "Sign in with Google"
    │                              ├──► (уже залогинено)
    │                              ├──► Create token / register
    │                              │
    │  Result (token/URL/screenshot)│
    │◄─────────────────────────────┤
```

### Как работает
1. Пользователь один раз логинит Google-аккаунт (`magilanss80@gmail.com`) в Chrome на ПК
2. После этого на всех сайтах, где есть "Sign in with Google" — достаточно одного клика
3. Агент посылает задачу ПК-агенту: что открыть, куда нажать, что скопировать
4. ПК-агент выполняет в Chrome, отдаёт результат агенту

### Setup
- На ПК устанавливается Playwright (`pip install playwright && playwright install chromium`)
- Создаётся локальный скрипт-мост, который слушает команды от Hermes
- Пользователь логинит Google в браузере один раз

### Варианты реализации моста
1. **Telegram-бот** — Hermes пишет ПК-агенту задачу, тот выполняет
2. **Webhook API** — на ПК запущен простой HTTP-сервер, Hermes шлёт POST-запросы
3. **Shared файл** — Hermes пишет задачу в файл, ПК-агент читает и выполняет

### Pitfalls
- **Google может попросить подтверждение** при входе с нового устройства/IP. Решение: первый вход делает пользователь руками
- **2FA/OTP** — если включена двухфакторка, понадобится одноразовый код. Пользователь должен его предоставить
- **Отключён ПК** — если компьютер выключен, мост недоступен. Для таких случаев Layer 3
- **Безопасность** — ПК-агент имеет доступ к аккаунту. Хранить инструкции локально, не логгировать полные пароли/токены

---

## Слой 3 — Proxy + Stealth + CAPTCHA Solving (резерв)

### Цель
Полная самостоятельность агента — зарегиться на любом сайте без участия пользователя и без ПК-агента.

### Состав

| Инструмент | Роль | Цена |
|---|---|---|
| **BrightData / Oxylabs / Smartproxy** | Резидентские прокси (IP реальных домов) | $15-50/мес |
| **Playwright Stealth / undetected-chromedriver** | Маскировка headless под реальный браузер | бесплатно |
| **2captcha / Anti-Captcha / CapSolver** | Решение reCAPTCHA через API | ~$1/1000 решений |
| **SMS-activate.org / 5sim.net** | Виртуальные номера для SMS-верификации | $1-3 за номер |

### Связка (flow для регистрации)
```
1. undetected-chromedriver (или playwright-stealth)
2. → через ТОЛЬКО резидентский прокси (BrightData)
3. → страница с reCAPTCHA → 2captcha API решает
4. → если нужен SMS → SMS-activate.org получает код
5. → регистрация завершена
```

### Провайдеры резидентских прокси
- **BrightData** (бывш. Luminati) — самый крупный, дорогой, $15/мес за entry
- **Oxylabs** — сравнимый по качеству
- **Smartproxy** — дешевле (~$10/мес), но бывают блокировки
- **IPRoyal** — бюджетный вариант

### CAPTCHA solving
- **2captcha.com** — классика, работает со всеми видами reCAPTCHA, hCaptcha
- **Anti-Captcha.com** — аналог
- **CapSolver** — новее, AI-based, решает сложные капчи
- **Цена**: ~$1 за 1000 решений reCAPTCHA v2
- **Интеграция**: библиотеки для Python (`2captcha-python`, `capsolver`)

### Stealth-инструменты
- **undetected-chromedriver** — патченный ChromeDriver, не детектится
- **playwright-stealth** — Playwright + evasive patches
- **puppeteer-extra + puppeteer-extra-plugin-stealth** — для Node.js
- **selenium-wire** — перехват запросов, подмена заголовков

### Pitfalls
- **Совместимость** — undetected-chromedriver нужно обновлять при каждом обновлении Chrome
- **Стоимость** — резидентские прокси платные. Для частых операций может быть дорого
- **Юридические риски** — обход CAPTCHA может нарушать ToS сервисов. Использовать этично
- **Качество прокси** — дешёвые резидентские прокси могут быть заблокированы сайтами

---

## Типовые сценарии

### Сценарий: регистрация на HuggingFace
1. ❌ Layer 1 не поможет — **CloudFront WAF блокирует датацентровый IP** до того, как доходит до Google OAuth
   - Даже если успешно получить токен через OAuth, CloudFront на `/join` и `/login` блокирует VPS IP с HTTP 403
   - HuggingFace использует CloudFront + reCAPTCHA — двойная защита
2. ✅ Layer 2: ПК-агент → Chrome на Windows (домашний IP) → huggingface.co/login → Sign in with Google → Settings → Tokens → Create → вернуть `hf_...`
   - Это **единственный работающий путь** для регистрации на HF с датацентрового агента
3. ❌ Layer 3 (Residential Proxy): теоретически — прошёл бы через резидентский прокси. Практически — CAPTCHA на HF очень агрессивная даже для реальных IP

### Сценарий: зайти на уже существующий аккаунт HuggingFace (через API)
1. ✅ Если у пользователя **уже есть токен** `hf_...`, агент может использовать HF API без браузера
   - `huggingface_hub` библиотека → `login(token="hf_...")` → работает через API
   - CloudFront не блокирует API-эндпоинты, только веб-интерфейс
2. Токен сохраняется в `/opt/data/state/hf_token.json`

### Сценарий: отправить письмо через Gmail
1. ✅ Layer 1: OAuth refresh token → Gmail API → `users.messages.send()`
2. Не требует браузера, работает всегда

### Сценарий: прочитать фото из Google Photos
1. ✅ Layer 1: OAuth → Photos Library API → `mediaItems.search()`

---

## Verification

После настройки каждого слоя проверить:

**Layer 1 (OAuth)**:
```bash
curl -H "Authorization: Bearer $(cat /opt/data/vault/google_tokens.json | jq -r '.access_token')" \
  "https://gmail.googleapis.com/gmail/v1/users/me/profile"
```

**Layer 2 (PC Agent Bridge)**:
- Отправить тестовую задачу ПК-агенту: открыть https://example.com и сообщить заголовок страницы

**Layer 3 (Stealth + Proxy)**:
- Запустить undetected-chromedriver через BrightData прокси и открыть huggingface.co — ожидать HTTP 200, не 403

---

## Reference-файлы

| Файл | О чём |
|------|-------|
| `references/chinese-llm-provider-tokendance.md` | EastAI/TokenDance — китайский LLM API-агрегатор на движке New API. Полностью OpenAI-совместим. Архитектура, API endpoints, альтернативные протоколы (Anthropic/Gemini), процедура подключения. |

| `references/zerotoken-free-ai-proxy.md` | ZeroToken — бесплатный AI API-прокси через браузерную автоматизацию. Позволяет конвертировать бесплатные веб-аккаунты AI (Claude, ChatGPT, Gemini, Grok, DeepSeek и др.) в OpenAI-совместимый локальный API. Node.js, Playwright, порт 18790. |

## Related / absorbed skills

`agent-web-autonomy` has been absorbed into this skill. It was a shorter, higher-level summary of the same 3-layer architecture. Its content is fully covered here.

## History
- **2026-06-25**: Created. Capture of the 3-layer agent internet identity architecture from the Magellan account integration session.
- **2026-06-25**: Patched OAuth script — added redirect_uri = urn:ietf:wg:oauth:2.0:oob (fixes 400 error). Added pitfalls: Test Users requirement, API Enablement, write_file tool quirk. Added user workflow preference (explain → do → tell). Added Типовые ошибки table to reference doc.
- **2026-06-25**: Added Calendar OAuth scopes (calendar.readonly, calendar.events) and Calendar API enablement. Added exception handling for scope change warnings in exchange script. Added pitfalls: auth code expiration, scope change warning crash, Photos API requires Production mode.
- **2026-06-25**: Created `google-tools.py` — unified CLI tool for Gmail/Drive/Calendar (status/list/send/upload/read/create). Added `references/google-tools-guide.md`. Created `google-services` skill for agent consumption. Updated Keeper/Chief Programmer/Synthesizer SOUL.md with Google Drive commands. Documented Photos API permanent limitation for Desktop App OAuth — not fixable even in Production mode.
- **2026-06-26**: Added Docs/Sheets API support to google-tools.py (create-doc, create-sheet, docs, sheets commands). Docs/Sheets file creation works via Drive API always, content writing requires separate API enablement. Updated google-services skill with full command reference. Updated agent-web-authentication setup steps to include Docs/Sheets APIs.
- **2026-06-26**: Added Google Services sections to 8 agent SOUL.md files: Business Assistant (Gmail+Docs+Sheets), Copywriter (Docs+Gmail), RLM Analyst (Sheets), Scout (Drive+Gmail), Growth Agent (Sheets), Keeper (Drive), Chief Programmer (Drive), Synthesizer (Drive). Created unified google-tools.py with docs/sheets commands. Pitfall: --rows format = semicolons for rows, commas for cells (e.g. "h1,h2;v1,v2"). Pitfall: --range defaults to A1, always specify A1:C10 to get all data.
