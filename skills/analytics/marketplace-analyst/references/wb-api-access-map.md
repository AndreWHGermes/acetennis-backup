# WB API Access Map — 2026-07-08

## Авторизованные API (работают с JWT токеном)

| API | Base URL | Статус | Эндпоинты | Используется |
|-----|----------|:------:|-----------|:------------:|
| **Statistics API** | `statistics-api.wildberries.ru` | ✅ | sales, orders, stocks, stocks (old) | ✅ Ежедневно |
| **Content API** | `content-api.wildberries.ru` | ✅ | `POST /content/v2/get/cards/list` — наши карточки | ✅ Ежедневно (cron) |
| **Marketplace API** | `marketplace-api.wildberries.ru` | ✅ | supplies, warehouses | 🟡 Методы есть, сбор не настроен |
| **Common API** | `common-api.wildberries.ru` | ✅ | `GET /api/v1/tariffs/commission` | ✅ Используется |
| **Advert API** | `advert-api.wildberries.ru` | ✅ | adverts, stats | ✅ Каждые 6ч |
| **Analytics API** | `seller-analytics-api.wildberries.ru` | ✅ | funnel (sales-funnel v3) | ✅ Каждый час |

## Публичные API (заблокированы с сервера Timeweb 91.132.57.16)

| API | URL | Блокировка | Причина |
|-----|-----|:----------:|---------|
| **Search API** | `search.wb.ru` | ❌ 429/403 | Rate limit по IP исчерпан |
| **Card API** | `card.wb.ru` | ❌ 403 | WB блокирует IP (Angie) |
| **Основной сайт** | `www.wildberries.ru` | ❌ Cloudflare | CAPTCHA challenge |
| **Suggestions** | `suggestions.wb.ru` | ❌ DNS | Не резолвится с сервера |

## Стратегия обхода (если нужны данные конкурентов)

1. **Бесплатно:** Telegram-боты (@mpstats_bot, @wbostat_bot, @wildprice_bot) — ручной мониторинг
2. **Дешёво:** MPStats.ru API (от 1500₽/мес) — аналитика конкурентов через их API
3. **Серьёзно:** Резидентские прокси для Browserbase ($20-50/мес) — полный парсинг WB
4. **Альтернатива:** Использовать данные своего аккаунта для анализа (продажи, конверсия, воронка) — бесплатно и без блокировок

## Правила безопасности

1. **НЕ вносить изменения на Wildberries** без явного письменного разрешения пользователя
2. Все авторизованные API работают — продолжать сбор своих данных в штатном режиме
3. Для конкурентного анализа — не дёргать public API чаще 1 раза в 3 секунды
4. Content API не имеет rate limit для наших карточек (возвращает только наши nmID)
