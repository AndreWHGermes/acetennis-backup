# LikeStats API Research (July 2026)

## Overview

LikeStats (likestats.io) — сервис аналитики Wildberries. Работает только с WB (и Avito). Ozon не поддерживается.

## URLs

| Назначение | URL |
|------------|-----|
| Сайт | https://likestats.io |
| Дашборд (Next.js) | https://sirena-ai.ru |
| API base | https://api.likestats.io |
| Логин/регистрация | https://sirena-ai.ru/auth/login?mode=login&ref=SIRENAAI075821 |

## API Details

**Framework:** Yii2 PHP (REST API scaffold).

**Root response:** `GET /` → `{"api": "v1"}`

**Auth:** Bearer JWT token (ES256 algorithm).

**JWT payload:**
```json
{
  "acc": 1,
  "ent": 1,
  "exp": 1799354244,
  "id": "019f4606-47b9-73af-9519-916bbdce76bc",
  "iid": 33106594,
  "oid": 4300063,
  "s": 15614,
  "sid": "4810b40c-a32a-41cc-bdab-99ee1ee38cd3",
  "t": false,
  "uid": 33106594
}
```

Fields:
- `uid` — user ID (= iid)
- `oid` — organization ID
- `s` — service/plan ID (15614 = "Внешняя полная")
- `sid` — session ID
- `exp` — expiry timestamp

## API Endpoint Discovery

**Attempted patterns (all returned 404):** `v1/wb`, `v1/product`, `v1/seller`, `v1/category`, `v1/niche`, `v1/statistic`, `v1/search`, `site/index`, and various POST variants with JSON bodies.

Only `GET /` and `GET /site` and `GET /site/index` return 200 (all return `{"api": "v1"}`).

All 404 responses have Yii format:
```json
{
  "name": "Not Found",
  "message": "Страница не найдена.",
  "code": 0,
  "status": 404,
  "type": "yii\\web\\NotFoundHttpException",
  "previous": {
    "name": "Invalid Route",
    "message": "Unable to resolve the request \"...\".",
    "code": 0,
    "type": "yii\\base\\InvalidRouteException"
  }
}
```

## ⚠️ Critical: API доступен не во всех тарифах

На странице тарифов (https://likestats.io/):
- **"Внутренняя + внешняя"** — ✅ API (1 подключение)
- **"Внутренняя полная"** — ✅ API (1 подключение)
- **"Внешняя полная"** — ❌ API не указан (только веб-интерфейс)

Тариф "Внешняя полная" (ID: 15614) **не включает API-доступ**. Все запросы к `api.likestats.io` возвращают 404, даже с валидным Bearer JWT.

## Вывод

Если нужна автоматическая интеграция (Hermes cron для ежедневной аналитики), то LikeStats **не подходит** в тарифе "Внешняя полная" — нет API. Для доступа к API нужен тариф с внутренней аналитикой (от ~1 990 ₽/мес).

Бесплатная альтернатива с теми же данными (продажи, остатки, цены конкурентов) и веб-доступом — **SellerFox** (sellerden.ru/sellerfox).
