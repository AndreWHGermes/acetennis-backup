# Как вытащить OAuth-данные из существующего Google Cloud проекта

## Если проект уже создан (твой случай)

Ты уже зашёл под нужным аккаунтом в https://console.cloud.google.com и проект существует.

Куда нажать:

### ① Найти Credentials
- Открой **https://console.cloud.google.com/apis/credentials**
- В списке **OAuth 2.0 Client IDs** найди существующий клиент

### ② Вытащить JSON
- Справа от клиента — иконка **⬇ Download** (стрелка вниз)
- Нажми — скачается `client_secret_XXXXXXXX-XXXX.apps.googleusercontent.com.json`
- Скинь этот **JSON файл** сюда (в Telegram)

### ③ Если нет Download — Edit
- Нажми на **карандашик ✏️** (Edit)
- Скопируй и напиши сюда два поля:
  - **Client ID** (длинная строка)
  - **Client Secret** (тоже строка)

## Формат JSON, который нужен

Файл, который мы ожидаем, выглядит так:

```json
{
  "installed": {
    "client_id": "XXXXXXXX-XXXX.apps.googleusercontent.com",
    "project_id": "hermes-agent-XXXXX",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "GOCSPX-XXXXXXXXXXX"
  }
}
```

После его получения:
1. Сохраняем в `/opt/data/vault/google_client_secret.json`
2. Запускаем OAuth Desktop flow (ссылку кидаем тебе)
3. Ты логинишься → Allow → скидываешь код
4. Я обмениваю на refresh token

## Consent Screen — добавить тестового пользователя

Перед OAuth-авторизацией — пользователя нужно добавить в Test Users.

Если этого не сделать → Google выдаёт ошибку:
> **"Доступ заблокирован: приложение не прошло проверку Google"** (403 access_denied)

### Как исправить
1. https://console.cloud.google.com/apis/credentials/consent
2. Раздел **Test users** → **Add Users**
3. Ввести email аккаунта, под которым будете авторизовывать (например, `magilanss80@gmail.com`)
4. **Save**

## Если API не включены

После успешной OAuth-авторизации Google может выдать:
> **"Gmail API has not been used in project ... before or it is disabled."**

Это **не ошибка OAuth** — токен получен. Нужно просто включить API:

Проверить и включить:
- **https://console.cloud.google.com/apis/library/gmail.googleapis.com** → должен быть **ENABLED**
- **https://console.cloud.google.com/apis/library/drive.googleapis.com** → ENABLED
- **https://console.cloud.google.com/apis/library/photoslibrary.googleapis.com** → ENABLED
- **https://console.cloud.google.com/apis/library/calendar-json.googleapis.com** → ENABLED

Если какой-то не включён — нажми **Enable**.

## Photos API — нужен Production режим

Google Photos Library API может не работать в **Testing**-режиме даже при верных scopes.
Ошибка: `"insufficient authentication scopes"` (хотя tokeninfo подтверждает наличие photoslibrary scope).

**Решение:** перевести приложение в Production:
1. https://console.cloud.google.com/apis/credentials/consent
2. Найти **Publishing status** → **Publish App**
3. После публикации — перевыпустить OAuth flow (получить новый код от пользователя)

Если какой-то не включён — нажми **Enable**.

## Важно
- Используется **OAuth Desktop App** (не Web, не Android)
- Refresh token бессрочный
- Для Desktop app Verification не нужен (Google не блокирует до 100 пользователей)
- **redirect_uri обязателен**: без `urn:ietf:wg:oauth:2.0:oob` Google выдаёт 400 ошибку
- **prompt=consent**: без него Google может не отдать refresh token

## Типовые ошибки и их решения

| Ошибка | Причина | Решение |
|--------|---------|--------|
| 400 "Missing required parameter: redirect_uri" | Не указан redirect_uri | В скрипте: `flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"` |
| 403 "App not verified / access_denied" | Пользователь не добавлен в Test Users | Consent Screen → Test users → Add Users |
| 403 "API has not been used" | API не включён в проекте | Открыть ссылку из ошибки → Enable |
| Токен получен, но нет refresh_token | Нет `prompt=consent` | Добавить `prompt="consent"` в authorization_url |
| write_file искажает переменные Python | Баг инструмента | После write_file читать через read_file для проверки |
