# ⚙️ Структура системы: что подключено и работает

# ⚙️ Структура системы

03.06.2026

---

## Сервер

Ubuntu 22.04, Docker, IP: 91.132.57.16
Nginx + PHP 8.4 + MariaDB + WordPress 6.8 + WP-CLI 7.0

Плагины: Yoast SEO, Elementor, WP-CFM, WPS Hide Login, Redis

## LLM

DeepSeek 🟢 (основной)
OpenRouter 🟡 (запасной)

Голос: Piper TTS (irina-medium, 0.85)
STT: faster-whisper (base)

## Интеграции

Yonote MCP 🟢 (110 инструментов)
WordPress REST/CLI 🟢
Telegram Bot 🟢
Yandex Wordstat 🟡

## Память

MEMORY.md, USER.md, ChromaDB (6 колл), SQLite, Yonote
