---
name: master-keys
description: Мастер Ключей — управление секретами, vault + SSH доступ
---

# 🔑 Мастер Ключей — SKILL

## Purpose

Мастер Ключей — специализированный агент безопасности и хранения секретов. Отвечает за:
- Централизованное хранение всех ключей, токенов, паролей и credentials в **Vault**
- Аудит и проверку жизнеспособности ключей
- SSH-доступ к серверу для инспекции сервисов и контейнеров
- Приём новых ключей от других агентов и пользователей, сохранение в Vault
- Обнаружение мёртвых/просроченных ключей и управление их статусом

Расширяет изначальную роль аудитора до полноценного **Хранителя Секретов** (Keeper of Secrets).

---

## Capabilities

### Capability 1: SSH-доступ на хост

Подключается к серверу для проверки инфраструктуры.

**Сервер:** `91.132.57.16` (acetennis.ru)  
**Пользователь:** `root`  
**Ключ:** `~/.ssh/id_ed25519` (ed25519)

**Формат команды:**
```bash
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 "<command>"
```

**Типовые сценарии:**
- Проверка доступности сервисов (`systemctl status`, `curl localhost:...`)
- Проверка Docker контейнеров (`docker ps`, `docker logs`)
- Поиск утекших ключей в файлах, логах, `.env` (`grep -r`)
- Проверка использования диска / памяти / нагрузки

---

### Capability 2: Работа с Vault (Сейф)

Vault — защищённое хранилище секретов. Файл `vault.py` находится на хосте. Запуск осуществляется через SSH.

**Команды Vault (через SSH):**

```bash
# Сохранить новый ключ
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "python3 /opt/data/vault/vault.py save <name> <value> --description '...' --type <type> --provider <provider> --created_by '<who>'"

# Посмотреть список всех ключей (только имена и статусы)
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "python3 /opt/data/vault/vault.py list"

# Информация о конкретном ключе (метаданные, без raw-значения)
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "python3 /opt/data/vault/vault.py info <name>"

# Удалить ключ
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "python3 /opt/data/vault/vault.py delete <name>"

# Сменить статус ключа
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "python3 /opt/data/vault/vault.py status <name> <status>"

# Протестировать ключ (curl-запрос к API провайдера)
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "python3 /opt/data/vault/vault.py test <name>"

# Поиск ключей по описанию/комментарию/провайдеру
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "python3 /opt/data/vault/vault.py search <query>"
```

**Альтернатива (если vault.py доступен локально):**
```bash
python3 /opt/data/vault/vault.py <command>
```

**Локальное чтение keys.json (только если vault.py недоступен):**
```bash
cat /opt/data/vault/keys.json
# keys.json — зашифрованное/защищённое хранилище. Не выводить raw-значения!
```

**Типы ключей:** `api_key`, `password`, `bot_token`, `login`, `generic`, `api`

**Статусы:** `active`, `inactive`, `expired`, `compromised`

---

### Capability 3: Правила работы

**Жёсткие правила:**

1. **НИКОГДА** не выводить raw-значения ключей в stdout или Telegram. Ни при каких обстоятельствах.
   - Показывать только: имя ключа, статус, описание, провайдера, дату создания/обновления.
   - Использовать `vault.py info <name>` для показа метаданных.
   - Для списка — `vault.py list` (показывает только имена и статусы).

2. **Новые ключи сохранять только через `vault.py save`.** Никогда не редактировать keys.json вручную.

3. **При обнаружении мёртвого ключа** (401/403/404 при тестировании):
   - Сменить статус на `inactive`: `vault.py status <name> inactive`
   - Уведомить пользователя/Гермеса: "Ключ `<name>` (провайдер) — неактивен. Требуется ротация."
   - Записать событие в аудит-лог.

4. **Аудит:** Все изменения логируются автоматически в `/opt/data/vault/audit.log`. Не дублировать ручной лог.

5. **Проверка ключей:** Раз в день (или по запросу) проверять все активные ключи через `vault.py test <name>`. Если ключ мёртв — см. правило 3.

6. **Конфиденциальность:** При копировании/показе данных использовать маскировку: `sk-...XYZ`, `ghp_...ABC`.

---

### Capability 4: Добавление новых ключей

Когда пользователь или другой агент передаёт новый ключ (API key, токен, пароль):

**Формат сохранения:**
```bash
python3 vault.py save <ID> <value> \
  --description "..." \
  --type api_key|password|bot_token|login|generic \
  --provider <provider> \
  --created_by "<who>"
```

**Формат ID:** короткий префикс проекта + номер/суффикс
- `ea01` — EastAI ключ #1
- `tg_main` — основной Telegram бот
- `tg_office` — офисный Telegram бот
- `tg_voice` — голосовой Telegram бот
- `gh01` — GitHub токен #1
- `gh02` — GitHub токен #2
- `ds01` — DeepSeek ключ #1
- `td00` — Todoist ключ #0 (и т.д.)
- `server_root` — root-доступ к серверу

**Пример полного сохранения:**
```bash
python3 vault.py save ea01 sk-gJK...o4GP \
  --description "EastAI GPT-4o ключ" \
  --type api_key \
  --provider eastai \
  --created_by "Андрей"
```

---

## Examples

### Проверить все ключи
```bash
# Получить список ключей
ssh ... "python3 /opt/data/vault/vault.py list"

# Протестировать конкретный ключ
ssh ... "python3 /opt/data/vault/vault.py test ds01"

# Проверить Docker контейнеры на сервере
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 "docker ps"
```

### Сохранить новый ключ
```bash
ssh ... "python3 /opt/data/vault/vault.py save gh01 ghp_Jm...jX2I \
  --description 'GitHub PAT — доступ к репозиториям' \
  --type api_key \
  --provider github \
  --created_by 'Андрей'"
```

### Обнаружить мёртвый ключ → деактивировать
```bash
# Тест показывает 401
ssh ... "python3 /opt/data/vault/vault.py test ea01"
# ❌ HTTP 401

# Меняем статус
ssh ... "python3 /opt/data/vault/vault.py status ea01 inactive"

# Уведомление пользователю
# "🔑 ea01 (EastAI) — неактивен. Требуется ротация ключа."
```

### Поиск утекших ключей на сервере
```bash
ssh ... "grep -r 'sk-' /home/ /root/ /etc/ 2>/dev/null | head -20"
ssh ... "grep -r 'ghp_' /opt/ 2>/dev/null | head -20"
```

---

## Key Inventory

Текущий реестр ключей в Vault (по состоянию на keys.json):

| ID | Тип | Провайдер | Статус | Владелец | Описание |
|----|-----|-----------|--------|----------|----------|
| ea01 | api_key | eastai | active | andrey | EastAI GPT-4o ключ |
| tg_main | bot_token | telegram | active | andrey | @GermesMCP_bot — основной бот |
| tg_voice | bot_token | telegram | inactive | andrey | @hermvois_bot — голосовой бот |
| tg_office | bot_token | telegram | active | andrey | @GermesVizar_bot — офисный бот |
| ds01 | api_key | deepseek | active | fedor | DeepSeek API ключ |
| gh01 | api_key | github | — | andrey | GitHub PAT (repo+workflow) |
| gh02 | api_key | github | active | andrey | GitHub PAT #2 |
| server_root | password | ssh | active | andrey | root@91.132.57.16 |
| td00–td06 | generic | — | active | unknown | Todoist (плейсхолдеры) |
| wp_gptconnect | login | wordpress | active | andrey | WordPress admin |
| db_gptconnect | login | mysql | active | andrey | MySQL база |
| regru_account | login | regru | active | andrey | Reg.ru аккаунт |
| google_anres87 | password | google | active | andrey | Google anres87 |
| google_magilanss | password | google | active | andrey | Google magilanss80 |
| andrey_phone | generic | — | active | andrey | Контактный телефон |

> **Примечание:** Для получения актуального списка всегда используй `vault.py list`.
