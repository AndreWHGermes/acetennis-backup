# Gateway Topic Filtering — диагностика и решение

## Контекст

В Hermes Office настроена супергруппа с топиками. Бот (@GermesMCP_bot) добавлен в группу, Gateway запущен. 
Но сообщения от пользователей (Миша, Фёдор и др.) в топиках не доходят до агента.

## Причина

Gateway фильтрует входящие сообщения по двум параметрам:

```yaml
# /opt/data/config.yaml
telegram:
  allowed_chats: ''            # какие chat_id разрешены (пусто = только home_channel)
  allowed_user_ids:            # какие user_id разрешены
  - 399924132                  # только Андрей
  home_channel: 399924132      # канал по умолчанию
```

Gateway получает все апдейты от Telegram, но отбрасывает те, что:
- от user_id не из `allowed_user_ids`
- из chat_id не из `allowed_chats`

## Симптомы

В логах gateway только сообщения из личного чата:
```
grep "inbound message" /opt/data/logs/gateway.log
2026-06-09 06:38:10 inbound message: ... chat=399924132  # только это
```

Нет сообщений с `chat=-1003989022466` (супергруппа).

## Решение

### Вариант A — Разрешить супергруппу

Добавить ID группы в `allowed_chats`:

```yaml
telegram:
  allowed_chats: '-1003989022466'      # ID супергруппы
  allowed_user_ids: []                 # не фильтровать по пользователям
  # или перечислить всех участников
  allowed_user_ids:
  - 399924132                          # Андрей
  - <misha_user_id>                    # Миша
  - <fedor_user_id>                    # Фёдор
  - <linxuan_user_id>                  # Линьзуань
```

### Вариант B — Отключить фильтрацию

```yaml
telegram:
  allow_all_users_if_no_allowlist: true
  allowed_chats: ''
  allowed_user_ids: []
```

После изменения — перезапустить gateway:

```bash
hermes gateway restart
```

## Проверка

```bash
# Мониторим логи
tail -f /opt/data/logs/gateway.log | grep "inbound message"

# Должны появиться записи вида:
# inbound message: ... chat=-1003989022466 ... msg='привет'
```

## Важные замечания

1. **Бот НЕ обязан быть администратором** группы для получения сообщений. Достаточно быть участником.
2. `getChatAdministrators` возвращает 404, если бот не админ — это нормально, не ошибка.
3. `getUpdates` тоже возвращает 404 при попытке вызвать параллельно с gateway — gateway уже "забрал" ленту апдейтов.
4. After config change: gateway restart обязателен.

---

## Dual-Gateway: продвинутое решение для параллельной обработки

Если одного gateway недостаточно (апдейты из группы обрабатываются только после завершения диалога с пользователем), можно запустить **два gateway на одном профиле** с разными токенами ботов.

### Схема

```
Порт 8642 — Gateway 1: @GermesMCP_bot (личный чат с Андреем)
Порт 8643 — Gateway 2: @second_bot (только супергруппа -1003989022466)
                     ↓
            Общая БД сессий (state.db)
            Общие навыки, память, конфиг
```

### Конфигурация второго gateway (без клонирования профиля)

**⚠️ АНТИПАТТЕРН: `hermes profile create --clone`**

Клонирование профиля НЕ копирует навыки, память и user profile. Второй профиль будет пустым.

**Правильный подход:** создать второй config.yaml и запустить второй gateway из того же профиля:

```bash
cat > /opt/data/config-office.yaml << 'YAML'
# Копия /opt/data/config.yaml, изменяем только:
gateway:
  port: 8643
  host: 0.0.0.0
telegram:
  enabled: true
  bot_token: <токен_второго_бота>
  allowed_chats: '-1003989022466'
  allowed_user_ids:
  - 399924132
  - 474423901
  - 432117799
  - 1227070896
  allow_all_users_if_no_allowlist: true
  home_channel: ''
  # Все остальные секции (model, agent, skills, etc.) — как в основном
YAML

# Запустить второй gateway с кастомным конфигом:
HERMES_HOME=/opt/data CONFIG_PATH=/opt/data/config-office.yaml \
  /opt/hermes/.venv/bin/hermes gateway run --port 8643 &
```

### Важно
- Два бота в Telegram — обязательно! Один токен = один gateway. Два gateway с одним токеном = 409 Conflict.
- Второй бот должен быть администратором супергруппы (создать через @BotFather, добавить в группу, сделать админом).
- Конфигурация профиля supergroup использует config.yaml из `~/.hermes/profiles/supergroup/config.yaml`, НЕ из `~/.hermes/config.yaml`.
- Оба gateway пишут в одну БД сессий (`~/.hermes/sessions/`), поэтому агент видит историю из обоих каналов.
