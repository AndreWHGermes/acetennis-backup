# Реестр ключей Бизнес-Машины (29.06.2026)

## Структура vault (keys.json)

| ID | Описание | Тип | Статус | Полный? |
|----|----------|-----|--------|---------|
| ds01 | DeepSeek API (основной LLM) | api_key | active | ❌ усечён `sk-49e...01b1` |
| ea01 | EastAI GPT-4o | api_key | active | ❌ усечён `sk-gJK...o4GP` |
| tg_main | @GermesMCP_bot (основной) | bot_token | active | ✅ В .env: 46 символов, работает |
| tg_office | @GermesVizar_bot (офисный) | bot_token | active | ❌ усечён `8745439816:***` |
| tg_voice | @hermvois_bot (голосовой) | bot_token | inactive | ❌ PLACEHOLDER |
| gh01 | GitHub PAT (AndreWHGermes) | api_key | active | ❌ усечён `ghp_Jm...jX2I` |
| gh02 | GitHub PAT #2 | api_key | active | ❌ усечён `ghp_l3...fNpO` |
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
| TokenDance | `sk-4tkg3r3wu...` (51 символ) | `/opt/data/.td_key` |

## Известные эндпоинты и ожидаемые ответы

### DeepSeek API
- URL: `https://api.deepseek.com/v1/models`
- Успех: HTTP 200 + JSON с моделями
- Невалидный ключ: HTTP 401 `{"error":{"message":"Authentication Fails...","type":"authentication_error"}}`

### OpenRouter API
- URL: `https://openrouter.ai/api/v1/models`
- Без ключа: HTTP 200 (публичный эндпоинт)
- С невалидным ключом: HTTP 401
- `/auth/key` требует cookie — прямая верификация ключа НЕВОЗМОЖНА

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

## Результаты последней верификации (29.06.2026)

### 🟢 Подтверждены (5)
- **@GermesMCP_bot (tg_main)** — getMe OK: id=8751647587, username=@GermesMCP_bot, «GermesMCP · Оркестратор»
- **google_anres87 SMTP** — App Password `xlwbwldabrtlucul` работает (SMTP_OK)
- **regru_account** — API nop → success, user_id=15817851, login=magilanss80@gmail.com
- **Yonote MCP** — подключён: Андрей Вишня (magilanss80@gmail.com), команда Expobaza
- **OpenRouter /models** — публичный эндпоинт: 339 моделей (сервис доступен)

### 🟡 Имплицитно работают (2)
- **DeepSeek ds01** — ключ `***` (3 символа) в .env. Модель deepseek-v4-pro активна, система работает. Прямая верификация невозможна.
- **OpenRouter auth** — ключ замаскирован. Auth-check через API невозможен (требует cookie). Имплицитно: если Hermes использует OpenRouter-модели — ключ работает.

### 🔴 Проблемы (8)
- **Kie.ai standard** — HTTP 403, error_code=1010 (ключ заблокирован) — 🚨 4-й день подряд!
- **Kie.ai extended** — HTTP 403, error_code=1010 (ключ заблокирован) — 🚨 4-й день подряд!
- **Google magilanss OAuth** — токен просрочен (expiry 2026-06-25, сегодня 29.06). Refresh token есть — нужен перевыпуск
- **@GermesVizar_bot (tg_office)** — токен `8745439816:***` усечён. Vault DOWN, не найден в env/процессах. Прямая верификация невозможна.
- **GitHub gh01** — токен `ghp_Jm...jX2I` усечён, vault DOWN, gh CLI не установлен
- **GitHub gh02** — токен `ghp_l3...fNpO` усечён, vault DOWN, gh CLI не установлен
- **EastAI ea01** — токен `sk-gJK...o4GP` усечён, vault DOWN
- **Google magilanss SMTP** — PLACEHOLDER, пароль не задан

### 🔴 Инфраструктура
- **Vault server** (localhost:8766) — ВЫКЛЮЧЕН (connection refused) — 3-й день подряд! vault.py: права 600 root, невозможно запустить без sudo

### ⚫ Не используется
- **@hermvois_bot (tg_voice)** — PLACEHOLDER, не активен

---

## 🚨 Хронические проблемы

### Kie.ai (4-й день блокировки)
- Оба ключа (standard + extended) возвращают 403/1010 с 26.06.2026
- Баланс: 92.5 ₽
- Требуется: связаться с поддержкой kie.ai / получить новые ключи

### Vault server (3-й день DOWN)
- 53% ключей невозможно верифицировать напрямую
- Требуется: `sudo chmod 644 /opt/data/vault/vault.py` на хосте
