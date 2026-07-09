---
name: wb-content-api
description: "WB Content API integration — сбор карточек товаров в ClickHouse, оптимизация описаний через LLM"
version: "1.0"
category: analytics
---

# WB Content API Integration

## Подключённые endpoint'ы

| Endpoint | URL | Назначение |
|----------|-----|-------------|
| Карточки товаров | `POST /content/v2/get/cards/list` | Получение всех карточек товаров продавца |

**Base URL:** `https://content-api.wildberries.ru`
**Токен:** Тот же JWT (WB_TOKEN_STATISTICS)

## Таблица в ClickHouse: raw_wb_cards

Создана 2026-07-08. Структура:

| Колонка | Тип | Описание |
|---------|-----|----------|
| snapshot_ts | DateTime | Время снимка |
| account_id | String | wb_aimo / wb_ip |
| nm_id | UInt64 | ID товара WB |
| imt_id | UInt64 | ID карточки |
| vendor_code | String | Артикул |
| brand | String | Бренд |
| title | String | Название |
| description | String | Описание |
| subject_name | String | Категория |
| subject_id | UInt64 | ID категории |
| photos | String | JSON фото |
| dimensions | String | JSON габариты |
| characteristics | String | JSON характеристики |
| sizes | String | JSON цены/размеры |
| tags | String | JSON теги |
| payload | String | Полный JSON карточки |

## Сбор данных

- **Скрипт:** `/opt/data/scripts/wb_cards_collector.py`
- **Расписание:** Ежедневно в 6:00 UTC через Hermes cron (wb-cards-daily-snapshot)
- **Режим:** no_agent (прямой скрипт)

## ПРАВИЛА

1. 🚫 **НЕ вносить изменения на Wildberries** без явного письменного разрешения пользователя. Только сбор данных, анализ, подготовка рекомендаций.
2. Все изменения карточек (названия, описания, цены, характеристики) — только после утверждения.
3. Content API возвращает только свои карточки — данные о конкурентах через этот API недоступны.
4. **Приоритет:** верификация данных → генератор картинок → создание карточек. Не перескакивать.

## Наши nmID

| nmID | Артикул | Описание | Аккаунт |
|------|---------|----------|---------|
| 299238616 | YR4RL8P03 | Пёрышко 3×100 (300 шт) | wb_aimo |
| 288504056 | YR4RL8P08 | Пёрышко 8×800 (800 шт) | wb_aimo |
| 786223965 | BOX/7+1 | Комплект для уборки дома | wb_aimo |
| 966861763 | YR4RL8P03 | Пёрышко 3×100 (300 шт) | wb_ip |
| 995902500 | YR4RL8P08 | Пёрышко 8×800 (800 шт) | wb_ip |
