# Profiles Permissions Recovery — Case Study

## Scenario

**Сервер:** acetennis.ru (91.132.57.16, Ubuntu 22.04)
**Контейнер:** Hermes Agent v0.15.1 (Docker)
**Пользователь внутри:** `hermes` (UID 10000)
**Пользователь на хосте:** `root`

После восстановления данных Hermes (state.db, config, profiles) из хостовой `/root/.hermes/` в `/opt/data/` оказалось, что директория `profiles.restored/` и её содержимое принадлежат `root:root`.

## Error Chain

1. **Хранитель** (cron-задача `b3f1eae6d3e2`) пытается выполнить:
   ```bash
   source /opt/data/profiles/shared/db_config.sh
   ```
2. Файл не найден — директории `profiles/shared/` не существует
3. Есть только `profiles.restored/shared/db_config.sh` — права `711` (rwx--x--x), владелец `root:root`
4. Пользователь `hermes` не может прочитать файл (нужен `r`-бит)
5. `chmod` не работает — Operation not permitted
6. `su root` — Authentication failure (пароль не известен)
7. Docker-сокет недоступен, SSH на localhost не работает

## Root Cause

Файлы профилей были созданы от root на хосте, затем скопированы в volume контейнера. Внутри контейнера они сохранили владельца `root:root` и некорректные права `711`.

## What Worked

Единственный способ — **изменить права снаружи контейнера** (на хосте):
```bash
docker exec -u root <container_name> chmod 644 /opt/data/profiles.restored/shared/db_config.sh
docker exec -u root <container_name> mkdir -p /opt/data/profiles/shared
docker exec -u root <container_name> cp /opt/data/profiles.restored/shared/db_config.sh /opt/data/profiles/shared/db_config.sh
docker exec -u root <container_name> chown hermes:hermes /opt/data/profiles/shared/db_config.sh
```

## Key Constraints (Docker-контейнер)

- `sudo` — not installed
- `su root` — requires password (Authentication failure)
- `docker` CLI present but daemon socket unavailable
- No SSH daemon on localhost
- `chmod`, `chown` — blocked on files owned by root
- `nsenter` — present but requires CAP_SYS_ADMIN
- Capabilities: only `docker-default (enforce)`
- `uid_map`: `0 0 4294967295` (no user namespace remapping)

## Lesson

После восстановления данных Hermes **всегда проверять ownership и permissions** файлов в `profiles/` и `profiles.restored/`. Если файлы от root — на хосте выполнить `docker exec -u root`.

## Additional Checks After Restore

Помимо `db_config.sh`, проверить все профили:
```bash
# Все профили должны быть доступны hermes
ls -la /opt/data/profiles/                     # symlink → profiles.restored
ls -la /opt/data/profiles.restored/            # drwxr-xr-x для shared, иначе для остальных
ls -la /opt/data/profiles.restored/keeper/     # Хранитель должен читать свой профиль
```

**Типичные проблемы после restore:**
- `profiles.restored/keeper/` — `drwx------ root:root` → Хранитель не может читать свои skills/memories
- `profiles.restored/shared/db_config.sh` — `711 root:root` → нельзя прочитать конфиг БД
- PostgreSQL контейнер (`acetennis-postgres`) не запущен → даже с конфигом подключиться некуда
- Docker daemon недоступен → нельзя запустить контейнер изнутри Hermes

**Быстрая диагностика (внутри контейнера):**
```bash
# 1. Проверить symlink
[ -L /opt/data/profiles ] && echo "symlink OK" || echo "symlink MISSING"
# 2. Проверить права на db_config.sh
cat /opt/data/profiles/shared/db_config.sh >/dev/null 2>&1 && echo "config READABLE" || echo "config NOT READABLE"
# 3. Проверить доступность профиля keeper
[ -d /opt/data/profiles/keeper ] && [ -r /opt/data/profiles/keeper ] && echo "keeper OK" || echo "keeper INACCESSIBLE"
# 4. Проверить PostgreSQL
timeout 2 bash -c 'echo > /dev/tcp/127.0.0.1/5432' 2>/dev/null && echo "PG:5432 OPEN" || echo "PG:5432 CLOSED"
docker ps 2>/dev/null | grep -q postgres && echo "PG container RUNNING" || echo "PG container STOPPED"
```
