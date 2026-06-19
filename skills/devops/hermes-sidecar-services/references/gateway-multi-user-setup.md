# Gateway Multi-User Setup for Supergroup (Hermes Office)

Настройка gateway для приёма сообщений от нескольких пользователей в одной супергруппе с топиками.

## Условия

1. Бот @GermesMCP_bot должен быть **администратором супергруппы** (иначе Telegram не отдаёт апдейты)
2. У каждого пользователя должен быть его user ID в `allowed_user_ids` конфига
3. `allowed_chats` — ID супергруппы
4. `allow_all_users_if_no_allowlist: true` — но это может не работать, если `allowed_user_ids` явно задан. Лучше всегда добавлять ID вручную

## Получение user ID

Через бота @userinfobot: переслать ему любое сообщение от пользователя → получить ID.

## Конфиг telegram

```yaml
telegram:
  enabled: true
  bot_token: 8751647587:***
  allowed_chats: '-1003989022466'       # ID супергруппы
  allowed_user_ids:
  - 399924132                           # Андрей
  - 474423901                           # Миша (@Mikhapiton)
  - 432117799                           # Фёдор (@fedorkap)
  - 1227070896                          # Линьзуань
  allow_all_users_if_no_allowlist: true
  home_channel: 399924132               # личный диалог Андрея
```

## Диагностика

```bash
# Смотреть входящие апдейты из группы
tail -f /opt/data/logs/gateway.log | grep "inbound message.*group:"

# Или конкретно топик 9 (Фёдор)
tail -f /opt/data/logs/gateway.log | grep "group:-1003989022466:9"

# Watcher-скрипт
bash /opt/data/scripts/group-watcher.sh 5
```

## Ограничение одного токена

Один бот-токен может обслуживать только один long polling процесс.
Два gateway с одним токеном → 409 Conflict.

## Параллельная обработка (Dual-Gateway, один профиль)

Для параллельной обработки топиков (не через очередь):

**⚠️ НЕ использовать `hermes profile create --clone`** — он не копирует навыки, память и user profile.

**Правильный подход:** запустить второй gateway из того же профиля (default) с отдельным config.yaml:

```bash
cat > /opt/data/config-office.yaml << 'YAML'
gateway:
  port: 8643
  host: 0.0.0.0
telegram:
  enabled: true
  bot_token: <второй_бот_токен>
  allowed_chats: '-1003989022466'
  allowed_user_ids:
  - 399924132
  - 474423901
  - 432117799
  - 1227070896
  allow_all_users_if_no_allowlist: true
  home_channel: ''
model:
  provider: deepseek
  default: deepseek/deepseek-chat
  base_url: https://api.deepseek.com
# ... остальные секции как в основном конфиге
YAML

# Запустить
HERMES_HOME=/opt/data CONFIG_PATH=/opt/data/config-office.yaml \
  /opt/hermes/.venv/bin/hermes gateway run --port 8643 &

# Проверить
curl -s http://127.0.0.1:8643/health
```

## Cron-watcher (observability)

Создан cron job `group-watcher` (job_id=1fd150be03f3), каждые 2 минуты:
- Проверяет лог gateway на inbound сообщения из группы
- В скрытом режиме (no_agent=true, deliver=local)
- Скрипт: ~/.hermes/scripts/group-watcher.sh
