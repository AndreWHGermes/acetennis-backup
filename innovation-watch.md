# Innovation Watch — найденные инструменты и подходы

## [2026-06-28] — GitHub (Hermes ecosystem)

**Что:** hermes-studio — Web dashboard for Hermes Agent
**Источник:** https://github.com/EKKOLearnAI/hermes-studio
**Суть:** Vue3/TypeScript веб-дашборд для Hermes Agent: мультиплатформенный AI-чат, управление сессиями, scheduled jobs, аналитика использования. Self-hosted, open-source. ⭐8579.
**Применимость к БМ:** BM сейчас управляет Hermes через CLI/Telegram. Веб-дашборд дал бы визуальное управление всеми агентами, сессиями и расписанием — значительное улучшение UX.

## [2026-06-28] — GitHub (LLM routing)

**Что:** Wayfinder Router — deterministic routing between local and hosted LLM
**Источник:** https://github.com/itsthelore/wayfinder-router
**Суть:** Python CLI для детерминированной маршрутизации запросов между локальными и хостинговыми LLM без использования дополнительной LLM для принятия решения. ⭐121, Apache 2.0, создан 17 июня 2026.
**Применимость к БМ:** Альтернативный подход к выбору модели (ср. model-selector skill). Детерминированное правило вместо LLM-голосования — может быть эффективнее для простых критериев выбора.
