# Реестр ключей Бизнес-Машины (27.06.2026)

## Структура vault (keys.json)

| ID | Описание | Тип | Статус | Полный? |
|----|----------|-----|--------|---------|
| ds01 | DeepSeek API (основной LLM) | api_key | active | ❌ усечён `sk-49e...01b1` |
| ea01 | EastAI GPT-4o | api_key | active | ❌ усечён `sk-gJK...o4GP` |
| tg_main | @GermesMCP_bot (основной) | bot_token | active | ❌ усечён `8751647587:***` |
| tg_office | @GermesVizar_bot (офисный) | bot_token | active | ❌ усечён `8745439816:***` |
| tg_voice | @hermvois_bot (голосовой) | bot_token | inactive | ❌ PLACEHOLDER |
| gh01 | GitHub PAT (AndreWHGermes) | api_key | active | ❌ усечён `ghp_Jm...jX2I` |
| gh02 | GitHub PAT #2 | api_key | active | ❌ усечён `ghp_l3...fNpO` |
| google_anres87 | Google SMTP anres87@gmail.com | app_password | active | ✅ `xlwbwldabrtlucul` |
| google_magilanss | Google OAuth magilanss80@gmail.com | app_password | active | ❌ PLACEHOLDER |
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

## Известные эндпоинты и ожидаемые ответы

### DeepSeek API
- URL: `https://api.deepseek.com/v1/models`
- Успех: HTTP 200 + JSON с моделями
- Невалидный ключ: HTTP 401 `{"error":{"message":"Authentication Fails...","type":"authentication_error"}}`

### OpenRouter API
- URL: `https://openrouter.ai/api/v1/models`
- Без ключа: HTTP 200 (публичный эндпоинт)
- С невалидным ключом: HTTP 401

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

## Результаты последней верификации (28.06.2026)

### 🟢 Подтверждены
- **@GermesMCP_bot (tg_main)** — getMe OK: id=8751647587, username=@GermesMCP_bot, «GermesMCP · Оркестратор»
- **google_anres87 SMTP** — App Password `xlwbwldabrtlucul` работает (SMTP_OK)
- **regru_account** — API nop → success, user_id=15817851, login=magilanss80@gmail.com
- **Yonote MCP** — подключён, пользователь Андрей Вишня (magilanss80@gmail.com), команда Expobaza

### 🟡 Имплицитно работают (не проверены прямой аутентификацией — ключ замаскирован в env `***`)
- **DeepSeek ds01** — активная модель deepseek-v4-pro, ключ используется системой. Прямая проверка через curl невозможна (ключ `***` во всех env).
- **OpenRouter** — публичный эндпоинт (339 моделей) доступен, но ключ замаскирован `***` в env. Auth-check возвращает 401 (no cookie).
- **@GermesVizar_bot (tg_office)** — токен отсутствует в .env, в vault усечён `8745439816:***`. Vault server DOWN — невозможно извлечь полный токен.
- **GitHub gh01/gh02** — токены усечены в vault (`ghp_Jm...jX2I`, `ghp_l3...fNpO`), `gh` CLI не установлен. Прямая верификация невозможна без vault server.

### 🔴 Мёртвые
- **Kie.ai standard** — HTTP 403, error_code=1010 (ключ заблокирован — ТРЕТИЙ день подряд! 🚨)
- **Kie.ai extended** — HTTP 403, error_code=1010 (ключ заблокирован — ТРЕТИЙ день подряд! 🚨)
- **google_magilanss80 SMTP** — PLACEHOLDER в vault, пароль не задан
- **Google OAuth token** — просрочен (expiry 2026-06-25)

### 🔴 Инфраструктура
- **Vault server** (localhost:8766) — ВЫКЛЮЧЕН (connection refused) — 2-й день подряд!
- **EastAI ea01** — ключ усечён `sk-gJK...o4GP`, vault DOWN — не проверен
