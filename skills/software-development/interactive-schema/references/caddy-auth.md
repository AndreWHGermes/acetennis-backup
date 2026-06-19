# Caddy basic_auth для защиты страниц

## Добавление basic_auth в Caddyfile

```caddy
app.spbstairs.info {
    basic_auth /schema/* {
        admin $2a$14$Prjo7snX5u07b2EKC9uWYOEJ7W1Mj70IzjX0StDiOtTMUBmt/n.zm
    }
    reverse_proxy localhost:8760
}
```

## Генерация хэша пароля
```bash
caddy hash-password -plaintext 'mypassword'
```

## Применение
```bash
caddy fmt --overwrite /etc/caddy/Caddyfile
caddy reload --config /etc/caddy/Caddyfile
```

## Важно
- `basicauth` — deprecated (Caddy v2.11+), использовать `basic_auth`
- `caddy fmt` убирает warning о форматировании
- После смены Caddyfile всегда `caddy reload`, не перезапуск

## Альтернатива: JS prompt (для простых случаев)
Если не нужна серьёзная защита — встроить проверку пароля через `prompt()` в сам HTML (см. SKILL.md основного навыка).
