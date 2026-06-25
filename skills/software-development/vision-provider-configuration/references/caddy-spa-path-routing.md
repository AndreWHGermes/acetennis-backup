# Caddy: Serving SPAs with custom paths

Ситуация: статический SPA (single-page application) лежит в `/var/www/dashboard/`, нужно чтобы он открывался по пути `/kanban` или `/office`.

## Решение: handle_path

Добавить в Caddyfile блок с `handle_path`, который перенаправляет путь на директорию с SPA:

```caddy
http://:8085 {
    # Специфичные пути (SPA роуты)
    handle_path /kanban* {
        root * /var/www/dashboard
        file_server
    }
    handle_path /office* {
        root * /var/www/dashboard
        file_server
    }
    
    # Другие маршруты
    handle_path /oauth-callback/* {
        reverse_proxy 172.17.0.2:8790
    }
    
    # Корень
    root * /var/www
    file_server
}
```

**handle_path** — удаляет совпавший префикс из пути перед передачей дальше.
**handle_path /kanban\*** — матчит `/kanban`, `/kanban/`, всё что начинается с `/kanban`.

## Редирект (альтернатива)

Если нужно просто перенаправить `/kanban` на `/dashboard/`:

```caddy
redir /kanban /dashboard/ 301
```

## Перезагрузка Caddy

```bash
caddy reload --config /etc/caddy/Caddyfile
```

## Питфоллы

1. **Порядок handle_path имеет значение.** Специфичные пути должны идти ДО общего `root * /var/www/file_server`.
2. **Звёздочка в handle_path важна.** `/kanban*` матчит `/kanban` и `/kanban/anything`. Без звёздочки только точное совпадение.
3. **После изменений проверить curl-ом.** Caddy reload не всегда подсвечивает ошибки конфига.
