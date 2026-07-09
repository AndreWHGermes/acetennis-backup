# SSH-Docker Backup Pipeline

Полный цикл бэкапа проекта через SSH + Docker (контейнер cms-php на хосте acetennis).

## Команды

```bash
# Шаг 1: Создать архив внутри контейнера
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php tar -czf /tmp/backup-NAME.tar.gz -C /var/www/html/start/ ."

# Шаг 2: Скопировать архив на хост
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker cp cms-php:/tmp/backup-NAME.tar.gz /tmp/"

# Шаг 3: Скопировать архив локально (на машину с Hermes)
scp -i ~/.ssh/id_ed25519 root@172.17.0.1:/tmp/backup-NAME.tar.gz /opt/data/

# Шаг 4 (опционально): Сделать доступным через web
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php cp /tmp/backup-NAME.tar.gz /var/www/html/start/backup-NAME.tar.gz"
# → http://91.132.57.16:8093/start/backup-NAME.tar.gz
```

## One-liner (все шаги сразу для terminal)

```bash
NAME="backup-$(date +%Y%m%d-%H%M%S)"
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php tar -czf /tmp/${NAME}.tar.gz -C /var/www/html/start/ ."
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker cp cms-php:/tmp/${NAME}.tar.gz /tmp/"
scp -i ~/.ssh/id_ed25519 root@172.17.0.1:/tmp/${NAME}.tar.gz /opt/data/
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php cp /tmp/${NAME}.tar.gz /var/www/html/start/${NAME}.tar.gz"
echo "✅ ${NAME}.tar.gz"
```

## Безопасность

- Всегда делать бэкап **ДО** любых изменений
- После изменений — сделать ещё один бэкап (свежая версия)
- Название архива: `backup-YYYYMMDD-HHMMSS.tar.gz`
- Хранить локально (Hermes) + на сервере (web-accessible)
- Не перезаписывать предыдущие бэкапы

## Восстановление из бэкапа

```bash
# Через tar в контейнере
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php bash -c 'tar -xzf /tmp/backup-NAME.tar.gz -C /var/www/html/start/'"

# Через docker cp (если tar на хосте)
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker cp /tmp/backup-NAME.tar.gz cms-php:/tmp/"
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php bash -c 'tar -xzf /tmp/backup-NAME.tar.gz -C /var/www/html/start/'"
```
