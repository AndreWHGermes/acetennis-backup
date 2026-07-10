# SellerFox — результаты исследования API

> Дата: 2026-07-09
> Заказчик: Михаил (@Mikhapiton) — школа тенниса «Эйс»

## Сайт и авторизация

- Основной сайт: `sellerfox.ru` (редирект на `sellerden.ru/sellerfox/`)
- Приложение (SPA): `sellerden.ru/sellerfox/app/`
- Система авторизации: **Sirena AI** (`sirena-ai.ru` — Next.js приложение)
- При входе через VK — редирект на sirena-ai.ru

## API

- **URL:** `sellerden.ru/sellerfox/api` (nginx frontend)
- **Статус:** ❌ **403 Forbidden** при любых запросах с сервера Timeweb
- **Причина:** nginx блокирует по IP на уровне сервера (не приложение)

## OAuth2-клиент (из личного кабинета)

- **Client ID:** `tUC5ZwgFGLy7TamKYjHuPriQqhxBNsvI`
- **Client Secret:** `EZfAkr8KiSQNtOls5z7uPxhvL6GdTD3a`
- **Composite key:** `{client_id}.{client_secret}`
- **Токен sirena-ai.ru (JWT):** ES256, payload: `{uid, oid, sid, iid, exp, acc, ent}`
- **Для чего:** Chrome-расширение (работает в браузере пользователя с его IP)

## Эндпоинты OAuth2

Все OAuth2 token endpoints возвращают 403:
- `sellerden.ru/oauth/token`
- `sellerden.ru/api/oauth/token`
- `sellerden.ru/sellerfox/api/oauth/token`
- `sirena-ai.ru/oauth/token`
- `api.likestats.io/v1/*` (LikeStats — другой сервис, не SellerFox)

## Как получать данные из SellerFox

**Вариант 1:** Через браузер (browser_navigate) — зайти в SPA, выгрузить CSV. 
**Вариант 2:** Через расширение Chrome — работает только в браузере пользователя.
**Вариант 3:** НЕ РАБОТАЕТ: server-to-server API (всегда 403).

## Вывод

SellerFox — **бесплатный веб-сервис без server-to-server API**. Для автоматической интеграции нужен платный сервис с API (MPStats).
