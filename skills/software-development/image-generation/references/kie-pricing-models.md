# Kie.ai Pricing Reference (25.06.2026)

## Конвертация

- **1 credit = $0.005 USD**
- Цена указана как credits и USD на https://kie.ai/pricing

## Image Models Pricing

### Google Nano Banana (Модель, которую используем)

| Размер | Credits | USD | Откуда |
|---|---|---|---|
| text-to-image, 1K | **4 cred** | **$0.02** | README MCP сервера + проверено (40→36 cred) |

### GPT Image 2 (из прайсинга на сайте)

| Тип | Размер | Credits | USD | Экономия |
|---|---|---|---|---|
| text-to-image | 1K | 6 | $0.03 | −86% |
| text-to-image | 2K | 10 | $0.05 | −78% |
| text-to-image | 4K | 16 | $0.08 | −80% |
| image-to-image | 1K | 6 | $0.03 | −86% |
| image-to-image | 2K | 10 | $0.05 | −78% |
| image-to-image | 4K | 16 | $0.08 | −80% |

### Flux 2 Flex (Black Forest Labs)

| Тип | Размер | Credits | USD | Экономия |
|---|---|---|---|---|
| text-to-image | 1K | 14 | $0.07 | −41.7% |
| text-to-image | 2K | 24 | $0.12 | −33.3% |
| image-to-image | 1K | 14 | $0.07 | −41.7% |
| image-to-image | 2K | 24 | $0.12 | −33.3% |

### Flux 2 Pro (Black Forest Labs)

Премиум. Цены уточнять на https://kie.ai/pricing?category=image

## Video Models (примеры)

| Модель | Разрешение | Credits/сек | USD/сек |
|---|---|---|---|
| bytedance/seedance-2-mini | 720P | 20.5 | $0.1025 |
| HappyHorse-1.1 | 1080P | 29 | $0.145 |

## Music Models (через generate endpoint)

| Модель | Credits/ген | USD |
|---|---|---|
| V3_5 | > 8.5 | > $0.04 |
| V4_5 | ~24 | ~$0.12 |
| V4_5PLUS/V5/V5_5 | > 68 | > $0.34 |

## Аккаунты (25.06.2026)

| Аккаунт | Ключ | Баланс | Доступ |
|---|---|---|---|
| Андрей Вишняков | standard | **0.5 cred** ($0.003) | ✅ playground API работает |
| Андрей Вишняков | extended | **0 cred** (401) | ❌ отозван |
| Magilan SS | standard | **28 cred** ($0.14) | ✅ playground API работает |

## Финансовый итог дня (потери)

| Категория | Количество | Credits | USD |
|---|---|---|---|
| Музыка (V4_5 generate) | ~4 запроса | 84 cred | $0.42 |
| Битые image запросы (jobs/createTask) | ~13 запросов | 52 cred | $0.26 |
| **Рабочие image запросы (playground)** | **~3 запроса** | **~12 cred** | **$0.06** |
| **Всего потрачено** | | **~148 cred** | **~$0.74** |

## Вывод

- **Правильный эндпоинт экономит ~6x** (4 cred вместо 24)
- Nano Banana — самая дешёвая image-модель на Kie.ai
- Для максимальной экономии: Pollinations (бесплатно) → Kie.ai Nano Banana ($0.02)
