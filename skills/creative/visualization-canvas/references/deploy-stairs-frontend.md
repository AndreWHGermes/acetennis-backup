# Деплой статики на stairs-frontend

## Контекст
- Домен: `spbstairs.info` (Caddy на хосте)
- Поддомен: `app.spbstairs.info` → `localhost:8760`
- Контейнер: `stairs-frontend` (nginx:alpine)
- Mount: `/root/stairs-frontend` → `/usr/share/nginx/html` (read-only)
- Сервер: `root@91.132.57.16` (пароль `@ceTenn1s`)

## Команда деплоя (одна строка)

```bash
sshpass -p '@ceTenn1s' ssh -o StrictHostKeyChecking=no root@91.132.57.16 \
  "cat > /root/stairs-frontend/schema/index.html && docker exec stairs-frontend nginx -s reload" \
  < /opt/data/stairs-miniapp/schema/index.html
```

## Проверка

```bash
curl -s -o /dev/null -w "%{http_code} %{size_download}" https://app.spbstairs.info/schema/
# Ожидается: 200 <размер>
```

## Структура на хосте

```
/root/stairs-frontend/
├── admin.html
├── client.html
├── manufacturer.html
├── surveyor.html
├── index.html
├── core-data.js
├── assets/
└── schema/
    └── index.html    ← холст (tldraw или схема)
```

## Примечания

- Mount read-only — нельзя писать внутрь контейнера (`docker exec ... mkdir` не сработает). Пиши на хост, потом `nginx -s reload`.
- Файл копируется через `cat >` с heredoc (stdin из локального файла через `<`). Это надёжнее чем `scp`.
- После копирования nginx перечитывает конфиг (reload, не restart) — мгновенно.
