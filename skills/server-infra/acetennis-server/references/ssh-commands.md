# SSH команды для сервера Фёдора

## Базовое подключение
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1
```

## Обновление файлов в контейнере cms-php

### Скопировать файл из hermes в cms-php
```bash
cat /path/to/local/file | ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i cms-php sh -c 'cat > /var/www/html/target/path'"
```

### Забрать файл из cms-php на локальную машину
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php cat /var/www/html/api/sections.php" > /tmp/local_copy.php
```

### Исполнить команду в контейнере
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php php -v"
```

## Проверка состояния

### Кто отвечает на порту 8093
```bash
curl -s -I http://91.132.57.16:8093/ | grep -i 'server:'
# Apache = ✅ правильно, Caddy = ❌ FrankenPHP
```

### Проверка админки
```bash
curl -s http://91.132.57.16:8093/ | grep -c "confirmDelete"
# Должно быть >= 2
```

### Проверка API
```bash
curl -s http://91.132.57.16:8093/api/sections.php | python3 -c "import json,sys; d=json.load(sys.stdin); print(f'{len(d)} секций')"
```

### Тест PUT (сохранение order)
```bash
curl -s -X PUT http://91.132.57.16:8093/api/sections.php \
  -H 'Content-Type: application/json' \
  -d '{"id":"fs-first","order":0}'
```

### Все Docker контейнеры
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'"
```

## Бэкапы

### Создать бэкап CMS
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "
docker cp cms-php:/var/www/html /tmp/cms-backup
cd /tmp && tar czf /root/backups/cms-acetennis-\$(date +%Y%m%d_%H%M%S).tar.gz cms-backup/
rm -rf /tmp/cms-backup
"
```

### Восстановить из бэкапа
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "
tar xzf /root/backups/cms-acetennis-20260701_211243.tar.gz -C /tmp/
docker cp /tmp/cms-backup/html/. cms-php:/var/www/html/
rm -rf /tmp/cms-backup
"
```

### Список бэкапов
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "ls -lh /root/backups/cms-*.tar.gz"
```

## Чистка контента (sections.json)

### Забрать, почистить, залить обратно
```bash
# 1. Забрать (сохранить в файл, не в stdout — избежать delegation_watcher мусора)
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php cat /var/www/html/data/sections.json" > /tmp/sections_raw.json 2>/dev/null

# 2. Почистить через python
python3 -c "
import json, re
with open('/tmp/sections_raw.json') as f:
    sections = json.load(f)
for s in sections:
    if 'html' in s:
        h = s['html'].replace('\r\n', '\n').replace('\r', '')
        lines = [l.strip() for l in h.split('\n') if l.strip()]
        h = re.sub(r'\n{3,}', '\n\n', '\n'.join(lines))
        h = h.replace(' style=\"\"', '')
        s['html'] = h
with open('/tmp/sections_clean.json','w',encoding='utf-8') as f:
    json.dump(sections, f, ensure_ascii=False, indent=2)
"

# 3. Залить обратно
cat /tmp/sections_clean.json | ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i cms-php sh -c 'cat > /var/www/html/data/sections.json'"

# 4. Пересобрать сайт
curl -s http://91.132.57.16:8093/api/build.php
```

## Убить случайно запущенные сервисы

### FrankenPHP
```bash
kill $(pgrep -f frankenphp)
```

### Python CMS
```bash
kill $(pgrep -f "cms_server.py")
kill $(pgrep -f "proxy_8093.py")
```
