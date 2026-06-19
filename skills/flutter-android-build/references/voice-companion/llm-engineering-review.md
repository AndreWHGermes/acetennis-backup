# GPT + Claude Code Engineering Review (June 2026)

## Что дали LLM-ревью

Получен полный production-ready код v3.0 от Claude Code + GPT Chat:

- Vosk grammar mode для "гермес"
- Потоковая запись PCM → файл
- PlaybackQueue
- Backend Proxy (FastAPI)
- AudioFocus
- Чёткий порядок приоритетов: Vosk → Streaming → Queue → Proxy → Focus

## Ревью архитектуры (v2.1.0)

**Оценка:** 7/10 (MVP, не production)

**Главная проблема — wake word не работает.** LISTENING mode никогда не переходит в RECORDING автоматически. В коде заглушка: "// Можно добавить детекцию по длительности речи, но пока только PTT"

**7 приоритетных задач от LLM:**

1. Vosk Wake Word (МАКСИМАЛЬНЫЙ ЭФФЕКТ)
2. Потоковая запись (RAM fix)
3. Playback Queue (качество воспроизведения)
4. State Machine (HermesController)
5. Telegram через сервер (безопасность)
6. AudioFocus (совместимость)
7. Локальный Whisper (будущее)

## Ключевые инженерные решения

- **Porcupine rejected** — кастомное слово "Гермес" требует платный AccessKey
- **Vosk grammar mode выбран** — не полный ASR, только поиск одного слова
- **graph/ удалён из модели** — для grammar mode не нужны FST файлы (экономия 63 MB)
- **split-per-abi** — только arm64-v8a для целевого телефона
- **FastAPI proxy** — убирает токен из APK

## Ограничения

- Vosk model ~45 MB (сжатая) → APK ~35 MB с split-per-abi
- Первый запуск: распаковка модели 5-10 сек
- Если Vosk не готов → PTT fallback
- Proxy на порту 8765 может блокироваться провайдером
