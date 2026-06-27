---
name: master-keys
description: >
  Security Officer + Port Manager Бизнес-Машины. Верификация ключей, управление
  портами (8085-8099), vault-операции, OWASP-сканирование. Ежедневный аудит
  всех секретов: API-ключи, Telegram-боты, SMTP, GitHub PAT, Reg.ru, Kie.ai.
triggers:
  - "проверь ключи"
  - "верификация ключей"
  - "какие ключи работают"
  - "проверь vault"
  - "проверь порты"
  - "какой порт свободен"
  - "назначь порт"
  - "освободи порт"
  - "secret scan"
  - "security audit"
  - "dead key"
  - "мёртвый ключ"
---

# 🔑 Мастер Ключей — Security Officer + Port Manager

## 🗺️ Главная обязанность: Реестр портов

Диапазон: **8085–8099** (15 портов).  
Инструмент: `/opt/data/tools/port-manager.py`  
Реестр: `/opt/data/registry/ports.md`

**Железный протокол перед назначением порта:**
1. `python3 /opt/data/tools/port-manager.py free` — узнать свободные
2. `python3 /opt/data/tools/port-manager.py check <PORT>` — проверить системно
3. `python3 /opt/data/tools/port-manager.py assign <PORT> "<project>" "<domain>"` — назначить
4. Проверить Caddyfile: `ssh root@172.17.0.1 "grep ':<PORT>' /etc/caddy/Caddyfile"`
5. При необходимости — добавить блок в Caddyfile и перезагрузить

**При завершении проекта:**
1. `port-manager.py release <PORT>` — освободить
2. Удалить блок из Caddyfile, перезагрузить

**Запрещено:** назначать без `check`, два проекта на один порт, порты вне 8085–8099.

---

## 🔐 Верификация ключей — полный протокол

### Источники ключей (в порядке приоритета)

1. **Vault server** (`python3 /opt/data/vault/vault.py query` — если запущен)
2. **keys.json напрямую** (`/opt/data/vault/keys.json`) — если vault server не запущен
3. **/proc/PID/environ** — переменные окружения запущенных процессов
4. **/proc/PID/cmdline** — токены в аргументах командной строки процессов
5. **/opt/data/.env** — переменные окружения Hermes (часто редектированы)
6. **/opt/data/state/*.json** — ключи в стейт-файлах (kie_keys.json и др.)

### Методы проверки по типу ключа

#### API-ключи (DeepSeek, OpenRouter, Kie.ai)
```bash
# Предпочтительно: Python (избегает проблем с bash-экранированием)
python3 -c "
import urllib.request, json
req = urllib.request.Request('https://api.deepseek.com/v1/models',
    headers={'Authorization': 'Bearer <KEY>'})
try:
    resp = urllib.request.urlopen(req, timeout=10)
    print('OK:', resp.status)
except urllib.error.HTTPError as e:
    print('FAIL:', e.code, e.read()[:200].decode())
"
```

#### Telegram-боты
```bash
curl -s 'https://api.telegram.org/bot<TOKEN>/getMe'
# Успех: {"ok":true, "result":{"id":...,"username":"..."}}
# Провал: {"ok":false,"error_code":404} — токен недействителен
```

#### SMTP (Google)
```bash
python3 -c "
import smtplib
s = smtplib.SMTP('smtp.gmail.com', 587, timeout=15)
s.starttls()
s.login('EMAIL', 'APP_PASSWORD')
s.quit()
print('SMTP_OK')
"
```

#### Reg.ru API
```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/nop' \
  -d 'username=EMAIL&password=PASSWORD'
# Успех: {"result":"success","answer":{"login":"...","user_id":...}}
```

#### GitHub PAT
```bash
# Если gh CLI установлен:
gh auth status
# Иначе:
curl -s -H 'Authorization: Bearer <TOKEN>' 'https://api.github.com/user'
```

#### Yonote
Токен в аргументах процесса yonote-dist:
```bash
# Найти PID динамически
YONOTE_PID=$(pgrep -f 'yonote-dist' | head -1)
cat /proc/$YONOTE_PID/cmdline | tr '\0' ' ' | grep -oP '--token \K\S+'
```
**Альтернативно — проверка через MCP** (надёжнее): Yonote MCP-инструменты (`mcp_yonote_auth_info`) проверяют подключение без ручного извлечения токена. Успешный ответ = ключ работает.

---

## 🔍 Поиск скрытых ключей на системе

Когда vault не работает, ищи ключи альтернативными методами:

```bash
# 1. Аргументы командной строки процессов
ps aux | while read line; do echo "$line"; done | grep -iE 'token|key|secret'

# 2. Окружение процессов
cat /proc/<PID>/environ | tr '\0' '\n' | grep -iE 'deepseek|telegram|token|api_key'

# 3. Стейт-файлы
grep -rl 'api_key\|token\|secret\|password' /opt/data/state/ 2>/dev/null

# 4. Поиск процессов с токенами в cmdline
for pid in $(pgrep -f 'token|--key' 2>/dev/null); do
  echo "PID=$pid: $(cat /proc/$pid/cmdline 2>/dev/null | tr '\0' ' ')"
done
```

---

## 🚨 Dead Key Detection

Признаки мёртвого ключа:
- **HTTP 401** — ключ невалиден/просрочен
- **HTTP 403** — ключ заблокирован или нет доступа
- **HTTP 404 на /getMe** — Telegram-токен недействителен
- **SMTP Authentication failed** — пароль приложения неверен

**При обнаружении мёртвого ключа:**
1. Зафиксировать в `system_events.log`
2. Пометить в vault как `inactive` (если vault сервер доступен)
3. Уведомить Андрея через supergroup

---

## 🏗️ Технические ограничения контейнера

В контейнере Hermes НЕТ:
- `ss`, `netstat` → использовать `/proc/net/tcp`
- `sudo` → читать файлы других пользователей нельзя
- `gh` CLI → GitHub проверять через curl
- `google-auth` модуля → google-tools.py не работает без установки
- Прямого доступа к vault server → если упал, читать keys.json напрямую

**Доступно:**
- Python3 с `urllib`, `smtplib`, `ssl`
- `curl`
- `/proc` filesystem
- `pgrep`, `ps`

---

## 📊 Формат отчёта

```
# 🔑 Мастер Ключей · Верификация (ДАТА)

| # | Ключ | Тип | Статус | Детали |
|---|------|-----|--------|--------|

🟢 Работают (N)
🔴 Проблемы (N)
🔴 Не проверены — усечены (N)
🟡 Частично (N)

🚨 Эскалация: [приоритет | проблема | действие]
```

## 📁 Связанные файлы

- `references/key-registry.md` — полный реестр ключей с ID, эндпоинтами и ожидаемыми ответами

---

## ⚠️ Pitfalls

- **Усечённые ключи в vault**: `keys.json` содержит значения с `...` и `***`. Полные ключи доступны ТОЛЬКО через работающий vault server.
- **Hermes маскирует ключи в env**: переменные окружения (`DEEPSEEK_API_KEY`, `TELEGRAM_BOT_TOKEN`, `OPENROUTER_API_KEY`) содержат буквально `***` (три звёздочки), а не усечённые значения. Извлечь полные ключи из env невозможно — только через vault.
- **OpenRouter /models публичный**: эндпоинт `https://openrouter.ai/api/v1/models` возвращает HTTP 200 без авторизации. Это НЕ подтверждает валидность ключа — только доступность сервиса.
- **Bash-экранирование**: ключи с `$`, `!`, `\` ломают curl. Используй Python `urllib` для сложных ключей.
- **Yonote PID не фиксирован**: номер процесса yonote-dist меняется при перезапусках. Используй `pgrep -f 'yonote-dist'` для динамического поиска.
- **execute_code недоступен в cron**: инструмент `execute_code` не работает в cron-сессиях. Используй `terminal()` с Python one-liner'ами — они работают без ограничений. Для сложной логики — несколько последовательных terminal-вызовов.
- **Reg.ru API требует POST**: GET с query-параметрами возвращает `ONLY_POST_ALLOWED`.
- **Kie.ai API**: эндпоинт `https://api.kie.ai/v1/chat/completions`, ошибка 403/1010 = ключ недействителен.
