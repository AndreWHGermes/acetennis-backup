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

## [2026-06-29] — GitHub (Hermes ecosystem)

**Что:** cc-switch — Desktop all-in-one assistant for Claude Code, Codex, OpenClaw, Gemini CLI & Hermes Agent
**Источник:** https://github.com/farion1231/cc-switch
**Суть:** Rust/TypeScript cross-platform desktop app (Tauri). Управление провайдерами, скиллами, MCP. Прямая поддержка Hermes Agent. 110 335⭐, 7299 forks, активный (pushed today). Сайт: ccswitch.io
**Применимость к БМ:** Нативный десктоп-клиент для Hermes Agent с GUI, управлением скиллами и провайдерами. Может заменить CLI-управление для Андрея. Огромный проект с большим комьюнити.

## [2026-06-29] — GitHub (Hermes ecosystem)

**Что:** hermes-desktop — Desktop Companion for Hermes Agent
**Источник:** https://github.com/fathah/hermes-desktop
**Суть:** TypeScript десктоп-приложение (12 846⭐). Веб-сайт hermesone.org. Управление Hermes Agent через GUI.
**Применимость к БМ:** Альтернатива cc-switch, специализированно для Hermes, меньше звезд но более сфокусированный.

## [2026-06-29] — GitHub (MCP/Persistent Memory)

**Что:** ArcRift — Persistent local memory layer for AI (MCP server + browser extension)
**Источник:** https://github.com/Eshaan-Nair/ArcRift
**Суть:** TypeScript проект (243⭐). Синхронизирует контекст между браузерными чатами (Claude, ChatGPT, DeepSeek) и локальными IDE-агентами (Cursor, Claude Code) через локальный SQLite knowledge graph. MCP-сервер для интеграции.
**Применимость к БМ:** Пересекается с RAG-memory и hermes-context-diagnostics. MCP-based подход к персистентной памяти может дать идеи для улучшения памяти Hermes.

## [2026-06-29] — HuggingFace (DeepSeek V4)

**Что:** DeepSeek V4 variants — GGUF (4-Expert) и NVFP4/FP8 Block форматы
**Источник:** huggingface.co — RedHatAI/DeepSeek-V4-Pro-NVFP4-FP8-BLOCK, cloudyu/DeepSeek-V4-Flash-4Expert-GGUF
**Суть:** Появились квантизированные версии DeepSeek V4 (Flash и Pro) — GGUF и NVFP4/FP8. Обновления от 29 июня 2026.
**Применимость к БМ:** BM использует DeepSeek V4 Flash как основную модель. GGUF-версии позволяют локальный запуск с меньшими требованиями к GPU/RAM.

## [2026-06-29] — GitHub (Agent orchestration)

**Что:** Overture — Agent orchestration and planning tool
**Источник:** https://github.com/SixHq/Overture
**Суть:** TypeScript (623⭐). Планирование и оркестрация AI-агентов. Поддерживает Claude Code, Codex, Copilot, DeepSeek, Gemini. Есть MCP-сервер.
**Применимость к БМ:** Может быть альтернативой или дополнением к multi-agent-router. Подход к планированию задач через MCP.

## [2026-06-29] — GitHub (Design/No-Code)

**Что:** open-design — Local-first, open-source Claude Design alternative
**Источник:** https://github.com/nexu-io/open-design
**Суть:** TypeScript десктоп-приложение (72 656⭐). 259+ скиллов, 142+ дизайн-системы. Создаёт прототипы сайтов, десктоп, мобильных приложений, слайды, изображения, видео. Поддерживает Claude Code, OpenClaw, Codex, Cursor, Hermes Agent и 17+ CLI. Sandboxed preview, экспорт в HTML/PDF/PPTX/MP4. Local-first, open-source.
**Применимость к БМ:** Прямая альтернатива Claude Design — но open-source и local-first. BM использует design-quality-standards и design-prototyping — open-design даёт практический инструмент для генерации дизайна без внешних API. 142+ готовых дизайн-систем = библиотека референсов.

## [2026-06-29] — GitHub (Memory/Context)

**Что:** MemOS — Self-evolving memory OS for LLM & AI Agents
**Источник:** https://github.com/MemTensor/MemOS
**Суть:** TypeScript проект (10 028⭐). Ультра-персистентная память для AI-агентов: гибридный retrieval, cross-task skill reuse, 35.24% экономии токенов. MCP-сервер, self-hosted. Поддерживает Claude, Hermes, ChatGPT, OpenClaw.
**Применимость к БМ:** Прямое пересечение с rag-memory и memory-hygiene. 35% экономии токенов = значительное снижение затрат на API. MCP-based подход может быть интегрирован в текущую архитектуру памяти Hermes.

## [2026-06-29] — GitHub (Memory/Context)

**Что:** claude-mem — Persistent Context Across Sessions for Every Agent
**Источник:** https://github.com/thedotmack/claude-mem
**Суть:** JavaScript (84 982⭐). Захватывает всё, что делает агент во время сессии, сжимает через AI, и инжектит релевантный контекст в будущие сессии. Работает с Claude Code, OpenClaw, Codex, Gemini, Hermes, Copilot. Использует ChromaDB, SQLite, RAG.
**Применимость к БМ:** #1 инструмент персистентной памяти для AI-агентов по звёздам. Прямая альтернатива/дополнение к memory-hygiene и rag-memory. Автоматическое сжатие контекста между сессиями — то, чем BM сейчас занимается вручную.
