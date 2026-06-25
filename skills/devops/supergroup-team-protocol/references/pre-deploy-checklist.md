# Чеклист перед деплоем сайта (обязательный)

## Проверка файла
- [ ] `grep '</html>' index.html` — файл не усечён
- [ ] `grep '^[0-9]\+|' index.html` — нет номеров строк
- [ ] `grep 'IntersectionObserver' index.html` — JS для анимаций есть
- [ ] `grep -c 'unsplash\|pngwing\|freepik\|pixabay' index.html` — 0 внешних CDN
- [ ] Все изображения ссылаются на `/images/*.webp`

## Проверка порта
- [ ] `grep ':PORT' /etc/caddy/Caddyfile` или `ss -tlnp | grep ':PORT'` — порт свободен
- [ ] Если занят — взять следующий свободный, не перетирать другие проекты

## Деплой
- [ ] `scp index.html root@172.17.0.1:/var/www/<project>/`
- [ ] `chmod 644 index.html && chown caddy:caddy index.html`
- [ ] Если новый проект: добавить блок в Caddyfile, `caddy fmt --overwrite && caddy reload`
- [ ] `curl -s -o /dev/null -w "%{http_code}" <URL>` — 200 OK

## Финальная проверка (САМАЯ ВАЖНАЯ)
- [ ] `browser_navigate(<URL>)` — открыть как пользователь, проверить что всё видно
- [ ] `browser_console()` — 0 ошибок JS
- [ ] `browser_get_images()` — все изображения загружены (width > 0)
- [ ] Если есть fade-in — проверить что элементы становятся видимыми при скролле

## История ошибок
- 24.06.2026: Отдал битую ссылку (порт 8089 был перезаписан другим проектом). Исправление: проверять порт.
- 24.06.2026: Отдал ссылку на сайт с номерами строк в HTML. Исправление: проверять grep '^[0-9]+\|'.
- 24.06.2026: Половина сайта была невидима (не было IntersectionObserver). Исправление: проверять grep 'IntersectionObserver'.
- 24.06.2026: PNG без реальной прозрачности (шашечки). Исправление: проверять Color type == 6 (RGBA).
