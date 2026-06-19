# Серверная чистка на 91.132.57.16

## Быстрая диагностика

```bash
# Диск
df -h /

# Крупные директории внутри контейнера
du -sh /opt/data/*/ | sort -rh | head -20

# Крупные файлы (>10MB)
find /opt/data -type f -size +10M -exec ls -lh {} \; | awk '{print $5, $NF}' | sort -rh | head -25

# Docker
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 "docker system df"
```

## Типовые цели для чистки (внутри контейнера)

| Цель | Паттерн поиска | Пример |
|---|---|---|
| Flutter/Dart проекты | `hermes_voice_app/`, `.pub-cache/`, `.dartServer/`, `.gradle/` | 332+553+220+42 MB |
| Дубликаты моделей | Одинаковые `.onnx` в разных папках | `piper-data/` vs `cache/piper-voices/` |
| Build-артефакты | `yonote-mcp-build/` (оставить `yonote-dist/`) | 101 MB |
| Node.js кеш | `node_modules/` в неактивных проектах | `stairs-crm/frontend/node_modules/` (92 MB) |
| Старые APK/ZIP | `*.apk`, `*.zip` в корне `/opt/data/` | `hermes_voice_app.apk` (87 MB) |
| Речевые модели | `vosk-model*.zip` | 24 MB × копии |
| Git-репозитории в неактивных проектах | `.git/` внутри заброшенных проектов | `cloud-code/repo/.git/` (24 MB) |
| `.pub-cache` | `~/.pub-cache` — Flutter-пакеты | 553 MB (не нужен без Flutter) |
| `.dartServer` | `~/.dartServer` — Dart LSP | 42 MB (не нужен без Dart) |
| Cron output (старый) | `cron/output/` файлы >7 дней | ~2 MB |

## Docker Cleanup (хост)

```bash
# Общая картина
docker system df

# Удалить висячие образы
docker image prune -a -f

# Удалить остановленные контейнеры
docker container prune -f

# Удалить неиспользуемые тома
docker volume prune -f
```

### Активные образы (не трогать)

| Image | Размер | Назначение |
|---|---|---|
| nousresearch/hermes-agent:latest | 3.21 GB | Hermes |
| mysql:8.0 | 799 MB | Stairs CRM |
| php:8.2-apache | 499 MB | Stairs CRM |
| nginx:alpine | 62 MB | Stairs CRM / static |

### Активные контейнеры (не трогать)

- hermes, hermes-gateway
- stairs-frontend, stairs-php, stairs-mysql
- acetennis-* (7 контейнеров — проект Фёдора)

### Docker overlay2 (41 GB)

Это слои активных контейнеров. Не удалять напрямую. Уменьшается только при пересборке образов.
