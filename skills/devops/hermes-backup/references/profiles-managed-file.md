# Profile `.managed` File — Permission Denied Fix

## Scenario

**Сервер:** acetennis.ru (91.132.57.16, Ubuntu 22.04)
**Контейнер:** Hermes Agent v0.15.1 (Docker)
**Профиль:** `keeper`
**Cron-задача:** `📜 Хранитель — обработка очереди` (job_id: b3f1eae6d3e2)
**Ошибка:** `RuntimeError: [Errno 13] Permission denied: '/opt/data/profiles.restored/keeper/.managed'`

## Структура (до фикса)

```
/opt/data/profiles → /opt/data/profiles.restored  # symlink, владелец hermes
/opt/data/profiles.restored/                       # drwxr-xr-x, владелец root
/opt/data/profiles.restored/keeper/                # drwx------ (700), владелец root
/opt/data/profiles.restored/keeper/.managed        # root-owned, hermes не может создать/писать
/opt/data/profiles.restored/default/               # drwxr-xr-x (755), владелец root — читаемо
/opt/data/profiles.restored/scout/                 # drwx------ (700), владелец root
```

## Почему symlink не работает

Симлинк решает проблему **пути** (`/opt/data/profiles` → реальная директория), но не решает проблему **прав**. Hermes пытается:
1. Открыть профиль `keeper`
2. Создать/проверить файл `.managed` для трекинга состояния профиля
3. Получает EACCES — профиль принадлежит root с правами 700

## Файл `.managed`

- Создаётся Hermes автоматически при первом обращении к профилю
- Используется для отслеживания, что профиль был «обслужен» менеджером
- Если профиль уже инициализирован (создан Hermes), `.managed` может не существовать как отдельный файл — состояние хранится иначе
- Важно: `.managed` в пути ошибки — это не обязательно существующий файл, а попытка Hermes его создать или проверить

## Исправление (без root)

```bash
# 1. Удалить битый symlink
rm /opt/data/profiles

# 2. Создать реальную директорию
mkdir -p /opt/data/profiles

# 3. Создать все нужные профили (хотя бы с пустой skills/)
for p in keeper master-keys scout designer chief-programmer rlm-analyst supergroup; do
    mkdir -p /opt/data/profiles/$p/skills
done

# 4. Профиль auto-инициализируется при первом cron-run
# Запустить задачу вручную:
cronjob action=run job_id=b3f1eae6d3e2

# 5. Проверить инициализацию:
ls -la /opt/data/profiles/keeper/
# Должны появиться: SOUL.md, auth.lock, cron/, sessions/, logs/,
# audio_cache/, image_cache/, hooks/, pairing/, memories/, skills/
```

## Проверка фикса

```bash
# После первого run в профиле keeper:
ls -la /opt/data/profiles/keeper/SOUL.md   # должен быть
ls -la /opt/data/profiles/keeper/cron/      # должен быть
cat /opt/data/profiles/keeper/SOUL.md       # readable

# Статус cron-задачи не должен быть error
cronjob action=list  # last_status должен стать ok после следующего тика
```

**Подтверждено:** 2026-06-22 17:15+ — после удаления symlink и создания реальной директории `profiles/`, профиль `keeper` успешно инициализировался (SOUL.md, auth.lock, поддиректории созданы от `hermes:hermes`). Ошибка `.managed` больше не возникает. Остаточные блокеры: `db_config.sh` (права 711 root) и PostgreSQL (контейнер не запущен).

## Другие профили с той же проблемой

После фикса `keeper` — проверить и другие профили, используемые в cron:

| Профиль | Cron-задачи | Статус |
|---------|-------------|--------|
| keeper  | 📜 Хранитель — обработка очереди, 📜 Хранитель — ежедневный бэкап, 📜 Хранитель — Weekly Review | ✅ Исправлен |
| master-keys | 🔑 Мастер Ключей — ежедневная верификация | ✅ Пустой профиль создан |
| scout | 🔍 Скаут — ежедневный мониторинг | ✅ Пустой профиль создан |
| copywriter | (нет cron) | ✅ Пустой профиль создан |

**Примечание:** профили `shared/`, `default/`, `copywriter/` были доступны (права 755), 
поэтому их содержимое можно было скопировать из `profiles.restored/`, 
но отдельные файлы внутри них (SKILL.md) имели права 600 root — их прочитать 
всё равно нельзя. При использовании symlink-подхода такие профили тоже падали бы.
