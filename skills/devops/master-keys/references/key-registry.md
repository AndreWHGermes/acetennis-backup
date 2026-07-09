# Реестр ключей Бизнес-Машины (09.07.2026)

## Структура vault (keys.json)

| ID | Описание | Тип | Статус | Полный? |
|----|----------|-----|--------|---------|
| ds01 | DeepSeek API (основной LLM) | api_key | active | ✅ vault_hermes: 35 chars |
| ea01 | EastAI GPT-4o | api_key | active | ✅ vault_hermes: 57 chars (но HTTP 401 на token.eastai.com) |
| gemini | Gemini API (Google) | api_key | active | ✅ 53 символа в `.env` |
| td_main | TokenDance (EastAI) | api_key | active | ✅ `/opt/data/.td_key` 51 символ |
| td00–td06 | TokenDance (vault) ×7 | api_key | 🔴 | ❌ ВСЕ HTTP 401 — ротированы |
| tg_main | @GermesMCP_bot (основной) | bot_token | active | ✅ В .env: 46 символов |
| tg_office | @GermesVizar_bot (офисный) | bot_token | 🔴 | ❌ Токен НЕ НАЙДЕН в системе |
| tg_voice | @hermvois_bot (голосовой) | bot_token | inactive | ❌ PLACEHOLDER |
| gh01 | GitHub PAT (AndreWHGermes) | api_key | active | ❌ усечён `ghp_Jm...jX2I` (vault: 13 chars) |
| gh02 | GitHub PAT #2 — работает | api_key | active | ✅ keys.json: 40 chars, user=AndreWHGermes |
| google_anres87 | Google SMTP anres87@gmail.com | app_password | active | ✅ `xlwbwldabrtlucul` |
| google_magilanss | Google OAuth magilanss80@gmail.com | app_password | active | ❌ PLACEHOLDER (OAuth просрочен) |
| regru_account | Reg.ru API | password | active | ✅ `C5_2xKcU` |
| server_root | root SSH доступ | password | active | ❌ PLACEHOLDER |
| wp_gptconnect | WordPress gptconnect.tw1.ru | password | active | ✅ `a6b7q3lk` |
| db_gptconnect | MySQL gptconnect | password | active | ✅ `U2cBtmam` |

## Ключи ВНЕ vault (обнаружены в системе)

| Сервис | Токен | Где найден |
|--------|-------|-----------|
| Yonote | `WVJHiUzTBGNKqZQKo0TOpgjttgQWzW1XZTIjY5` | `/proc/$(pgrep -f yonote-dist)/cmdline` (PID динамический) |
| Kie.ai standard | `9b4454ede842bf5d1191c30ba0d8bbbc` | `/opt/data/state/kie_keys.json` |
| Kie.ai extended | `027f7c2526c5eb7a73450bed0560868e1dab7ed2fa7ca20fadbe626ba3281364` | `/opt/data/state/kie_keys.json` |
| TokenDance | `sk-4tkg3r3wu...` (51 символ) | `/opt/data/.td_key` — 🔑 **ЕДИНСТВЕННЫЙ РАБОТАЮЩИЙ** |

## TokenDance-ключи в vault (td00–td07)

vault_hermes содержит 7 дополнительных TokenDance-ключей с именами `td00`–`td06`. **Все возвращают HTTP 401** (обнаружено 07.07.2026). Это старые/ротированные ключи. Единственный работающий TokenDance-ключ — в `/opt/data/.td_key`.

| ID | Статус | Где |
|----|:------:|-----|
| `.td_key` | 🟢 OK (15 моделей) | `/opt/data/.td_key` |
| td00 | 🔴 401 | vault |
| td01 | 🔴 401 | vault |
| td02 | 🔴 401 | vault |
| td03 | 🔴 401 | vault |
| td04 | 🔴 401 | vault |
| td05 | 🔴 401 | vault |
| td06 | 🔴 401 | vault |

## Известные эндпоинты и ожидаемые ответы

### DeepSeek API
- URL: `https://api.deepseek.com/v1/models`
- Успех: HTTP 200 + JSON с моделями
- Невалидный ключ: HTTP 401 `{"error":{"message":"Authentication Fails...","type":"authentication_error"}}`

### OpenRouter API
- URL: `https://openrouter.ai/api/v1/models`
- Без ключа: HTTP 200 (публичный эндпоинт)
- С невалидным ключом: HTTP 401
- `/auth/key` работает с Bearer токеном: HTTP 200, возвращает `{"data":{"label":"...","usage":...}}`. Проверено 03.07.2026.

### Reg.ru API
- URL: `https://api.reg.ru/api/regru2/nop` (POST)
- Успех: `{"result":"success","answer":{"login":"magilanss80@gmail.com","user_id":15817851}}`
- Неверный пароль: `{"result":"error","error_code":"NO_AUTH",...}`
- GET вместо POST: `{"result":"error","error_code":"ONLY_POST_ALLOWED"}`

### Kie.ai API
- URL: `https://api.kie.ai/v1/chat/completions`
- Успех: HTTP 200 + OpenAI-совместимый JSON
- Невалидный ключ (standard): HTTP 403, error_code=1010
- Невалидный ключ (extended): HTTP 403 Forbidden

### Telegram Bot API
- URL: `https://api.telegram.org/bot<TOKEN>/getMe`
- Успех: `{"ok":true,"result":{"id":...,"username":"@GermesMCP_bot",...}}`
- Невалидный токен: `{"ok":false,"error_code":404,"description":"Not Found"}`

### GitHub API
- URL: `https://api.github.com/user`
- Без ключа: HTTP 401 `{"message":"Requires authentication"}`
- С невалидным ключом: HTTP 401 `{"message":"Bad credentials"}`

### Google OAuth (magilanss80)
- Файл: `/opt/data/state/google_token.json`
- Проверка: поле `expiry` (ISO 8601). Если просрочен — нужен refresh через google-auth модуль
- SMTP anres87: App Password `xlwbwldabrtlucul` работает через smtplib (без google-модуля)

---

## Результаты последней верификации (09.07.2026)

### 🟢 Подтверждены (9)
- **DeepSeek ds01** — HTTP 200, 2 models (deepseek-chat, deepseek-reasoner) — через vault /query
- **OpenRouter** — HTTP 200, `/auth/key` OK, label=sk-or-v1-a7a... (из .env, включая закомментированные строки)
- **@GermesMCP_bot (tg_main)** — getMe OK: id=8751647587, «GermesMCP · Оркестратор» (из .env)
- **google_anres87 SMTP** — App Password работает (SMTP authenticated)
- **regru_account** — API nop → success, user_id=15817851
- **Yonote MCP** — OK: Андрей Вишня, Expobaza, last active 09.07.2026 03:03
- **Gemini API** — HTTP 200, 50 models (ключ из .env)
- **GitHub gh02** — OK: user=AndreWHGermes (из keys.json напрямую)
- **TokenDance (.td_key)** — HTTP 200, 15 models (с lenient SSL контекстом)

### 🔴 Проблемы (8)
- **Kie.ai standard** — HTTP 403, error_code=1010 — 🚨 **14-й день!**
- **Kie.ai extended** — HTTP 403, error_code=1010 — 🚨 **14-й день!**
- **Google OAuth magilanss** — ПРОСРОЧЕН 14 дней (expiry 2026-06-25)
- **EastAI ea01 (vault)** — HTTP 401 на token.eastai.com (ключ в vault полный, 57 chars, но невалиден)
- **TokenDance td00–td06 (vault)** — ВСЕ 7 ключей HTTP 401 — ротированы
- **@GermesVizar_bot (tg_office)** — ТОКЕН НЕ НАЙДЕН нигде в системе (vault: 14 chars, усечён)
- **SMTP magilanss80** — PLACEHOLDER_MAGILANSS, невозможна верификация
- **GitHub gh01** — усечён в vault (13 chars), невозможно верифицировать

### 🟡 Инфраструктура
- **Vault server** (8766) — перезапущен во время проверки (PID 101821 висел, сокет мёртв; kill -9 + exec python3 server.py восстановил). Важно: vault падает ПОВТОРНО в течение сессии — после 3+ запросов перепроверять health.
- TokenDance: рабочий ключ только в `/opt/data/.td_key`, vault-ключи td00–td06 — мусор
- OpenRouter из /proc — PermissionError, но ключ подтверждён через .env (закомментированные строки тоже проверяются)

### 🟡 Факты (09.07)
- **Vault restart**: `exec python3 server.py` в background=true — самый надёжный способ перезапуска. `python3 server.py &` не работает (процесс завершается мгновенно).
- **Vault `/list_all` (POST)**: возвращает метаданные, но значения ключей — пустые строки. Для получения значений используй `/query` (POST с `{"name":"..."}`).
- **TokenDance SSL**: `token.eastai.com` требует lenient SSL-контекст (`check_hostname=False, verify_mode=CERT_NONE`)
- **Vault endpoints**: `/list` (GET) — имена, `/list_all` (ТОЛЬКО POST) — метаданные (без значений), `/query` (POST) — значения
- **OpenRouter из .env**: ключ часто в закомментированной строке — проверять ВСЕ строки включая `#`

---

## 🚨 Хронические проблемы

### Kie.ai (14-й день блокировки, 09.07.2026)
- Оба ключа (standard + extended) возвращают 403/1010 с 26.06.2026
- Баланс: 92.5 ₽
- Требуется: связаться с поддержкой kie.ai / получить новые ключи

### TokenDance td00–td06 (обнаружено 07.07.2026)
- 7 ключей в vault_hermes возвращают HTTP 401 на token.eastai.com
- Единственный работающий ключ — в `/opt/data/.td_key`
- Требуется: удалить мёртвые ключи из vault или заменить на актуальные

### Vault server — периодически DOWN
- `pgrep -f vault_hermes` может показывать живой PID при мёртвом сокете (stale process)
- Фикс: `kill <PID> && terminal(background=true, "cd /opt/data/vault_hermes && python3 server.py")`, затем `curl http://127.0.0.1:8766/health`
- Требуется: `sudo chmod 644 /opt/data/vault/vault.py` на хосте для запуска оригинального vault

### Google OAuth magilanss (14-й день просрочки, 09.07.2026)
- Токен просрочен с 25.06.2026
- Refresh token есть — нужен перевыпуск через google-auth модуль

### @GermesVizar_bot — токен отсутствует (07.07.2026)
- Не найден ни в .env, ни в /proc, ни в vault, ни в state/*.json
- Если бот нужен — создать токен через @BotFather и сохранить в vault
