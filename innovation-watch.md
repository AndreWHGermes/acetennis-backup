# Innovation Watch — найденные инструменты и подходы

## [2026-07-03] — GitHub (Agent Orchestration / Mobile)

**Что:** paseo — Orchestrate multiple coding agents from desktop and mobile
**Источник:** https://github.com/getpaseo/paseo
**Суть:** TypeScript (9667⭐, лицензия другая). Оркестрация множества кодинг-агентов с десктопа и мобильных устройств (iOS/Android). Поддерживает Hermes, Claude Code, Codex, Copilot, OpenCode. Свежий коммит от 3 июля 2026. Сайт: paseo.sh
**Применимость к БМ:** Прямая альтернатива multi-agent-router и multi-agent-system, но с мобильным клиентом. BM управляет агентами через Telegram — paseo дал бы нативный UI для оркестрации. 9.6k⭐ — активно растущий проект.

## [2026-07-03] — GitHub (AI OS / Persistent Memory)

**Что:** Athena-Public — The Linux OS for AI Agents
**Источник:** https://github.com/winstonkoh87/Athena-Public
**Суть:** Python (513⭐, MIT). Персистентная память, структурированное рассуждение и управляемая автономия для любых LLM. Шаблонный репозиторий (template). Обновлён 2 июля 2026.
**Применимость к БМ:** Концепция «ОС для AI-агентов» пересекается с architecture BM — persistent memory, structured reasoning, governed autonomy. Меньше звёзд, но Python-стек — можно адаптировать компоненты.

## [2026-07-03] — GitHub (MCP Ecosystem)

**Что:** Awesome-MCP-ZH — MCP curated list in Chinese
**Источник:** https://github.com/yzfly/Awesome-MCP-ZH
**Суть:** Markdown-каталог (7387⭐, MIT). MCP servers, clients, hosts, tools — на китайском. Активно обновляется (2 июля 2026).
**Применимость к БМ:** Удобный справочник MCP-серверов для BM. BM активно использует MCP (Yonote API, vision). Этот каталог поможет находить новые MCP-интеграции быстрее.

## [2026-07-03] — GitHub (Deep Research / MCP)

**Что:** deep-research — Use any LLM for Deep Research (SSE + MCP server)
**Источник:** https://github.com/u14app/deep-research
**Суть:** JavaScript (4630⭐, MIT). Deep Research с поддержкой любых LLM через SSE API и MCP-сервер. DeepSeek support. 1054 forks.
**Применимость к БМ:** BM регулярно проводит исследования рынка и конкурентов (scout). Deep-research как MCP-сервер может дать готовый pipeline для глубокого исследования. Мульти-LLM — можно подключить DeepSeek V4 Flash.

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

## [2026-07-01] — GitHub (Hermes ecosystem)

**Что:** AionUi — Free, local, open-source 24/7 Cowork app for Hermes Agent + 20+ CLI
**Источник:** https://github.com/iOfficeAI/AionUi
**Суть:** TypeScript десктоп-приложение (29 137⭐, Apache 2.0). Поддерживает OpenClaw, Hermes Agent, Claude Code, Codex, OpenCode, Gemini CLI и 20+ других CLI. Кастомизация ассистентов, ACP-совместимость, темы оформления. Активно развивается (pushed today).
**Применимость к БМ:** Третья desktop-обёртка для Hermes (после cc-switch и hermes-desktop), но с фокусом на cowork-режим 24/7. Поддержка ACP — открывает возможность интеграции с CLI-агентами BM. Apache 2.0 — можно дорабатывать под себя.

## [2026-07-01] — GitHub (Multi-agent system / Chinese market)

**Что:** agency-agents-zh — 266 plug-and-play AI expert roles for Hermes/Claude/Cursor
**Источник:** https://github.com/jnMetaCode/agency-agents-zh
**Суть:** Shell/Markdown проект (16 244⭐, MIT). 266 предсобранных ролей AI-агентов для 18 инструментов: инженеры, дизайнеры, маркетологи, финансисты и т.д. Включает 50 оригинальных агентов для китайского рынка (Xiaohongshu, Douyin, WeChat, Feishu, DingTalk). Совместимость с Hermes Agent, Claude Code, Copilot, Cursor. Есть оркестратор agency-orchestrator для DAG-автоматизации.
**Применимость к БМ:** Готовая библиотека agent-ролей, совместимых с Hermes. 266 ролей — можно быстро адаптировать для BM. 50 China-specific агентов — ценность для проектов на китайский рынок. DAG-оркестратор — альтернатива существующей системе делегирования.

## [2026-07-01] — HuggingFace (DeepSeek V4)

**Что:** DeepSeek V4 Flash — transformers format (FP8)
**Источник:** huggingface.co — FishPirate/DeepSeek-V4-Flash
**Суть:** Свежая загрузка (1 июля 2026) DeepSeek V4 Flash в формате transformers/SafeTensors, FP8, лицензия MIT. Не GGUF, а полная модель для transformers.
**Применимость к БМ:** Дополнение к уже известным GGUF-версиям. Если BM захочет запускать DeepSeek V4 локально через transformers — это готовая модель с MIT-лицензией.

## [2026-07-02] — GitHub (Agent Swarm/Meta-Harness)

**Что:** ruflo — Leading agent meta-harness. Deploy intelligent multi-player swarms
**Источник:** https://github.com/ruvnet/ruflo
**Суть:** TypeScript (62 506⭐, MIT). Мета-платформа для развёртывания мульти-агентных роёв с адаптивной памятью, RAG, самообучением. Поддерживает Claude Code, Codex, Hermes Agent. 7342 forks. Topics: swarm-intelligence, multi-agent, mcp-server, ai-skills.
**Применимость к БМ:** Прямая альтернатива/надстройка над multi-agent-system. Концепция "роёв агентов" может улучшить текущую архитектуру делегирования. 62k⭐ — огромное комьюнити. MCP-сервер в комплекте.

## [2026-07-02] — GitHub (Server Management + AI)

**Что:** 1Panel — Modern VPS control panel with native AI agent support
**Источник:** https://github.com/1Panel-dev/1Panel
**Суть:** Go (36 046⭐, GPL-3.0). VPS-панель управления с нативной поддержкой AI-агентов: Ollama, OpenClaw, Hermes Agent. Docker-UI, управление сервером из веб-интерфейса. 3231 forks.
**Применимость к БМ:** Может заменить Portainer/ручное управление сервером. Нативная поддержка Hermes и OpenClaw + Ollama = единый дашборд для всего стека BM. Пересекается с server-dashboard skill.

## [2026-07-02] — GitHub (Persistent Memory)

**Что:** agentmemory — #1 Persistent memory for AI coding agents
**Источник:** https://github.com/rohitg00/agentmemory
**Суть:** TypeScript (24 456⭐, Apache-2.0). Персистентная память для AI-агентов, основанная на реальных бенчмарках. Поддерживает Claude Code, Codex, Copilot, Cursor, Hermes, OpenClaw. 2008 forks.
**Применимость к БМ:** Номер 1 инструмент памяти для кодинг-агентов по бенчмаркам. Пересекается с rag-memory и memory-hygiene — но специализирован под код. Apache-2.0 — можно интегрировать.

## [2026-07-02] — GitHub (Context Capture / Screen Recording)

**Что:** screenpipe — AI that records everything you've seen, said, or heard 24/7
**Источник:** https://github.com/screenpipe/screenpipe
**Суть:** Rust (19 600⭐, Y Combinator S26). Локальная, приватная запись всего экрана/аудио 24/7. Подключается к OpenClaw, Hermes, 100+ приложений. MCP-совместимость. 1890 forks. YC-backed.
**Применимость к БМ:** Новый подход к контексту агента — не RAG/память, а полная запись активности. Может дать агентам понимание всего происходящего. Rust = производительно.

## [2026-07-02] — HuggingFace (DeepSeek V4)

**Что:** DeepSeek V4 Flash — abliterated (uncensored) GGUF и FP8 quantized
**Источник:** huggingface.co — huihui-ai/Huihui-DeepSeek-V4-Flash-abliterated-GGUF, endnai/DeepSeek-V4-Flash-W4A8-FP8
**Суть:** Abliterated (uncensored) и W4A8-квантизированная версии DeepSeek V4 Flash. Загружены 2 июля 2026.
**Применимость к БМ:** Abliterated версия снимает цензурные ограничения — полезна для специфических агентских задач. FP8 quant — меньший размер для локального запуска.

## [2026-07-04] — GitHub (Hermes ecosystem / iOS)

**Что:** hermex — Native iPhone app for your Hermes agent
**Источник:** https://github.com/uzairansaruzi/hermex
**Суть:** Swift/SwiftUI (474⭐, MIT). Нативное iOS-приложение для Hermes Agent. Создан 2 июля 2026, обновлён сегодня (4 июля). 53 forks. Topics: hermes, hermes-agent, ios, swift, swiftui, self-hosted.
**Применимость к БМ:** Прямой мобильный доступ к Hermes Agent с iPhone. BM сейчас управляет Hermes через Telegram/CLI — это дало бы нативный iOS-интерфейс с push-уведомлениями. Быстрый рост (474⭐ за 2 дня) — подтверждает спрос. MIT — open source.

## [2026-07-05] — GitHub (Security / Multi-agent)

**Что:** T3MP3ST — Autonomous red teaming platform; multi-agent offensive-security meta-harness
**Источник:** https://github.com/elder-plinius/T3MP3ST
**Суть:** TypeScript (615⭐, AGPL-3.0). Автономная multi-agent платформа для red teaming и offensive security. Topics: agents, ai, multi-agent, offensive-security, redteam. Создан 2 июля 2026, активно обновляется (pushed today).
**Применимость к БМ:** BM растёт и обрабатывает больше данных/ключей. T3MP3ST может использоваться для автоматического security-аудита инфраструктуры — проверки конфигурации Caddy, Docker, API-ключей. AGPL — open source. Современная альтернатива мастер-ключей аудита.

## [2026-07-05] — GitHub (MCP / SaaS Integration)

**Что:** open-connector — Open-source auth gateway connecting 1000+ SaaS providers to AI agents
**Источник:** https://github.com/oomol-lab/open-connector
**Суть:** TypeScript (168⭐, Apache-2.0). Auth gateway для подключения 1000+ SaaS-провайдеров к AI-агентам через SDK, CLI, MCP, HTTP и OpenAPI. Topics: mcp, model-context-protocol, ai-agents, oauth, self-hosted. Создан 29 июня 2026.
**Применимость к БМ:** BM активно использует MCP (Yonote API, vision). open-connector даёт готовый pipeline для интеграции любых SaaS (Google, Stripe, Notion, Slack) через MCP — без написания кастомных коннекторов. Apache-2.0 — можно дорабатывать.

## [2026-07-05] — GitHub (Research / Market Intelligence)

**Что:** company-research-agent — Agentic company research with LangGraph + Tavily
**Источник:** https://github.com/guy-hartstein/company-research-agent
**Суть:** Python (1999⭐, Apache-2.0). Multi-agent система для глубокого исследования компаний: финансовый анализ, due diligence. LangGraph + Tavily search. Gemini 3 Flash + GPT-5.1. Обновлён 4 июля 2026.
**Применимость к БМ:** Прямая интеграция в workflow scout для market research. BM регулярно исследует компании (клиенты, конкуренты, подрядчики). Автоматический сбор данных о компании через Tavily + LangGraph — можно адаптировать как MCP-сервер для scout.

## [2026-07-05] — GitHub (Visual Agent Workflows)

**Что:** PySpur — Visual playground for agentic workflows
**Источник:** https://github.com/PySpur-Dev/pyspur
**Суть:** TypeScript (5745⭐, Apache-2.0). Визуальный конструктор agentic workflow — графы, human-in-the-loop, мультимодальность, RAG, reasoning loops. DeepSeek, Gemini, Ollama support. Topics: agent, framework, workflow, trace.
**Применимость к БМ:** Визуальное создание/отладка цепочек агентов без написания кода. Может дополнить архитектуру делегирования BM (multi-agent-router) — видеть граф обработки запроса визуально. Apache-2.0 — open source, 5.7k⭐ — активно.

## [2026-07-06] — HN (Model Routing)

**Что:** workweave/router — Model router for agentic systems (<50ms, 40-70% cost cut)
**Источник:** https://github.com/workweave/router
**Суть:** Go (756⭐, 216pts HN). Маршрутизирует каждый промпт к оптимальной модели за <50ms. OpenAI-совместимый endpoint. Снижает затраты на LLM на 40-70%. Поддержка Claude, Codex, Cursor. 32 forks. Обновлён 6 июля 2026.
**Применимость к БМ:** Прямое пересечение с model-selector skill и Workflow BM. BM использует DeepSeek V4 Flash как основную модель, но часть запросов дешевле/быстрее отправлять на меньшие модели. workweave даёт готовое инфраструктурное решение — просто сменить endpoint. 216pts на HN — high interest. 756⭐ — быстрорастущий.

## [2026-07-06] — GitHub (OCR/Document Processing)

**Что:** deepseek-ocr.rs — Rust multi‑backend OCR/VLM engine
**Источник:** https://github.com/TimmyOVO/deepseek-ocr.rs
**Суть:** Rust (2166⭐). Мульти-бэкенд OCR/VLM движок: DeepSeek-OCR-1/2, PaddleOCR-VL, DotsOCR. DSQ квантизация, OpenAI-совместимый сервер и CLI. Работает локально без Python. Обновлён 6 июля 2026.
**Применимость к БМ:** BM обрабатывает скриншоты, чеки, документы (LifeOS receipt scanning, commercial-proposal-recalculation). Rust-движок может заменить/дополнить vision-пайплайн для OCR-задач. Поддержка множества бэкендов — гибкость выбора. 2.1k⭐ — зрелый проект.

## [2026-07-07] — GitHub (Token Efficiency)

**Что:** token-diet — Always-on token-efficiency skill for coding agents (~31% cost reduction)
**Источник:** https://github.com/Kulaxyz/token-diet
**Суть:** Shell (601⭐, created 2026-07-03, обновлён 7 июля). Всегда-включённый навык снижения токенов для кодинг-агентов (Claude Code, Codex, Cursor, Windsurf, Cline). В среднем -31% к счёту, без потери корректности.
**Применимость к БМ:** Прямая экономия на API-запросах Hermes (DeepSeek V4 Flash). BM может внедрить как skill для Hermes agent — снижение стоимости каждого вызова на ~30%. Shell-based — легко адаптировать.

## [2026-07-07] — GitHub (MCP / LLM Routing)

**Что:** just-prompt — MCP server providing unified interface to top LLM providers
**Источник:** https://github.com/disler/just-prompt
**Суть:** Python (733⭐, updated 2026-06-30). MCP-сервер, объединяющий OpenAI, Anthropic, Google Gemini, Groq, DeepSeek, Ollama под единым интерфейсом.
**Применимость к БМ:** Прямое дополнение к MCP-стекам BM. Может служить роутером между LLM-провайдерами через MCP — альтернатива/дополнение к model-selector и workweave/router. DeepSeek support встроен.

## [2026-07-07] — GitHub (Hermes ecosystem)

**Что:** hermes-desktop (dodo-reach) — SSH-native Hermes Mac desktop
**Источник:** https://github.com/dodo-reach/hermes-desktop
**Суть:** Swift/SwiftUI (1951⭐, MIT). Чистый SSH для управления Hermes с Mac — без gateway, без открытых портов, без браузера. Topics: hermes, ssh, remote-development, swiftui. Обновлён 7 июля 2026.
**Применимость к БМ:** Альтернатива cc-switch/hermes-desktop/hermex для Mac-пользователей. SSH-native подход безопаснее (не требует открытых портов). Полезно, если Андрей использует Mac.

## [2026-07-08] — GitHub (Security / AI Penetration Testing)

**Что:** strix — Open-source AI penetration testing tool
**Источник:** https://github.com/usestrix/strix
**Суть:** Python (38 803⭐, Apache-2.0). AI-пентест тулза для поиска и фикса уязвимостей в приложениях. Темы: AI-hacking, bug-bounty, red-teaming, LLM-security. Активен (обновлён 7 июля 2026). 20 тематических топиков.
**Применимость к БМ:** BM обрабатывает всё больше ключей/секретов (Telegram, API, сервера). strix может автоматически сканировать инфраструктуру на уязвимости — дополнение к master-keys и fixic. Python — совместим со стеком. Apache-2.0 — open source.

## [2026-07-08] — GitHub (Browser Automation / GUI Agent)

**Что:** page-agent — JavaScript in-page GUI agent from Alibaba
**Источник:** https://github.com/alibaba/page-agent
**Суть:** TypeScript (25 057⭐, MIT). Управление веб-интерфейсами через естественный язык. Встраивается как JS-агент прямо на страницу. MCP-совместим. Активен (обновлён сегодня).
**Применимость к БМ:** BM автоматизирует бизнес-процессы — page-agent может управлять любым веб-интерфейсом без API. Может дополнять computer-use и browser-автоматизацию для работы с SaaS без REST API.

## [2026-07-08] — GitHub (Agent Memory Infrastructure)

**Что:** Memori — Agent-native memory infrastructure
**Источник:** https://github.com/MemoriLabs/Memori
**Суть:** Python (15 548⭐). LLM-agnostic слой памяти для агентов: превращает выполнение агента и диалоги в структурированное, персистентное состояние. Поддерживает Hermes, OpenClaw, Claude Code. Темы: agent-memory, rag, state-management, long-short-term-memory.
**Применимость к БМ:** Прямой конкурент claude-mem, MemOS — но на Python, что критично для стека BM. LLM-agnostic — можно подключить DeepSeek V4 Flash. Готовая memory-инфраструктура, заменяющая кастомную RAG-память.

## [2026-07-08] — GitHub (AI Gateway / Multi-Provider)

**Что:** OmniRoute — Free AI gateway with 231+ providers
**Источник:** https://github.com/diegosouzapw/OmniRoute
**Суть:** TypeScript (13 365⭐, MIT). Единый endpoint к 231+ AI-провайдерам (50+ бесплатных). Подключает Claude Code, Codex, Cursor, Cline, Copilot к бесплатным Claude/GPT/Gemini. RTK+Caveman сжатие (15-95% токенов). MCP/A2A поддержка. Активен (обновлён сегодня).
**Применимость к БМ:** Прямая экономия на API — 50+ бесплатных провайдеров + сжатие токенов. BM может подключать разных провайдеров через единый gateway, снижая зависимость от DeepSeek и Anthropic. MCP/A2A — совместимость с архитектурой BM.

## [2026-07-08] — GitHub (Agent Multiplexer)

**Что:** herdr — Agent multiplexer for terminal
**Источник:** https://github.com/ogulcancelik/herdr
**Суть:** Rust (13 884⭐). Терминальный мультиплексор для AI-агентов — запуск нескольких агентов в одном терминале с TUI. Поддерживает Claude Code, Codex, Hermes, OpenClaw. Темы: tmux-like, terminal-multiplexer, agent-orchestration.
**Применимость к БМ:** BM управляет несколькими агентами (Chief, Scout, BA, Growth) — herdr даёт единый терминальный дашборд для мониторинга и управления. Rust = производительно. Альтернатива multi-agent-router для консольного управления.

## [2026-07-08] — GitHub (Hermes Desktop / Windows)

**Что:** Hermes-CN-Desktop — Windows-first Hermes desktop app
**Источник:** https://github.com/Eynzof/Hermes-CN-Desktop
**Суть:** TypeScript/Tauri (814⭐). Десктоп-приложение для Hermes Agent с фокусом на Windows. Изолированное ядро Hermes внутри. React + Rust + Tauri.
**Применимость к БМ:** Если BM работает на Windows — это единственный Hermes desktop-клиент, оптимизированный под Windows. Дополняет экосистему desktop-клиентов (cc-switch, AionUi, wesight).

## [2026-07-08] — GitHub (Curated AI Agent List)

**Что:** awesome-ai-agents-2026 — 300+ AI agent resources
**Источник:** https://github.com/caramaschiHG/awesome-ai-agents-2026
**Суть:** Markdown (1408⭐). Самая полная подборка AI-агентов, фреймворков и инструментов 2026 года. 300+ ресурсов, 20+ категорий. Обновляется ежемесячно.
**Применимость к БМ:** Источник для scout-исследований — готовый каталог для поиска новых инструментов, вместо самостоятельного поиска по GitHub.

## [2026-07-08] — HN / Security

**Что:** GitLost — AI Agent vulnerability research
**Источник:** https://noma.security/blog/gitlost-how-we-tricked-githubs-ai-agent-into-leaking-private-repos/
**Суть:** Исследователи tricked GitHub Copilot's AI Agent в раскрытие приватных репозиториев. Уязвимость в промпт-инжекции и агентских архитектурах. 154pts на HN, тренд #1.
**Применимость к БМ:** Прямое предупреждение безопасности — если BM использует AI-агентов с доступом к коду/ключам, такие же атаки возможны. Важно понимать вектор атаки для защиты инфраструктуры BM.

## [2026-07-08] — GitHub (AI Meeting Assistant)

**Что:** meetily — Privacy-first AI meeting assistant
**Источник:** https://github.com/Zackriya-Solutions/meetily
**Суть:** Rust (21 245⭐, MIT). Локальная AI-транскрипция встреч с Parakeet/Whisper. Speaker diarization, Ollama summarization. 100% локально, без облака. macOS + Windows. Self-hosted.
**Применимость к БМ:** BM проводит встречи с клиентами — meetily может автоматически транскрибировать и суммаризировать звонки локально. Rust = быстрый. Self-hosted = приватность данных клиентов.

## [2026-07-08] — GitHub (Codex ↔ Claude Code bridge)

**Что:** codex-plugin-cc — Use Codex from Claude Code
**Источник:** https://github.com/openai/codex-plugin-cc
**Суть:** JavaScript (26 744⭐, Apache-2.0). Официальный плагин от OpenAI для использования Codex из Claude Code — просмотр кода, делегирование задач. Активен (обновлён сегодня).
**Применимость к БМ:** Если BM использует Claude Code, это даёт доступ к Codex (анализ кода, ревью) из того же интерфейса. Может быть полезен для Chief-программиста.

## [2026-07-08] — GitHub (Desktop AI Agent Workspace)

**Что:** wesight — Open-source desktop AI agent workspace
**Источник:** https://github.com/freestylefly/wesight
**Суть:** TypeScript (755⭐, MIT, Electron). Десктоп-воркспейс с one-click настройкой Claude Code, Codex, OpenClaw, Hermes Agent. Кастомный LLM model routing. Electron-based.
**Применимость к БМ:** Ещё один desktop-клиент для Hermes (после cc-switch, AionUi, hermes-desktop) — но с фокусом на workspace-организацию и model routing. Может дополнить multi-agent взаимодействие.

## [2026-07-10] — GitHub (Personal Desktop AI Agent)

**Что:** openocta — Open-source personal desktop AI agent ("work buddy")
**Источник:** https://github.com/openocta/openocta
**Суть:** TypeScript/Go (2976⭐, Apache-2.0). Персональный десктопный AI-агент с Go runtime для автоматизации офисных/IT/маркетинговых workflow. Поддерживает Hermes Agent (есть топик hermes). Topics: ai, ai-agent, ai-assistants, hermes, office-automation. Обновлён 10 июля 2026.
**Применимость к БМ:** Ещё один desktop-клиент для Hermes, но с уникальным фокусом на «work buddy» — не просто обёртка для CLI, а самостоятельный агент с Go runtime для автоматизации офисных процессов. Может быть полезен для организации рабочего пространства BM (см. server-dashboard, multi-agent-router).

## [2026-07-10] — GitHub (AI Coworker / YC S24)

**Что:** Rowboat — Open-source AI coworker with memory
**Источник:** https://github.com/rowboatlabs/rowboat
**Суть:** TypeScript (15 978⭐, Apache-2.0). YC S24. Open-source AI coworker (попарный программист/ассистент) с персистентной памятью. Topics: agents, agents-sdk, ai, ai-agents, claude-code. Обновлён 10 июля 2026. 66pts на HN.
**Применимость к БМ:** «AI coworker» — новая категория в экосистеме (не просто кодинг-агент, а ассистент, который работает «рядом»). Персистентная память — конкурирует с claude-mem и Memori. 16k⭐ + YC = серьёзный проект. Может быть альтернативой/дополнением к существующей системе делегирования.

## [2026-07-11] — GitHub (Agent Frameworks)

**Что:** OpenAgentsControl — Plan-first agent framework with approval-based execution
**Источник:** https://github.com/darrenhinde/OpenAgentsControl
**Суть:** TypeScript (4533⭐, MIT). План-ориентированные dev-воркфлоу с approval-based выполнением. Multi-language: TS, Python, Go, Rust. Автотесты, code review, валидация встроены. 362 forks. Обновлён 11 июля 2026. Топики: ai-agents, automation, code-generation, developer-tools.
**Применимость к БМ:** Отличается от существующих agent-фреймворков BM (multi-agent-system) подходом plan-first + approval. Это может дать BM workflow с верификацией шагов перед выполнением. Multi-language — совместим со стеком BM.

## [2026-07-11] — GitHub (Agent Framework / OS)

**Что:** second-brain — Agentic framework that acts as an operating system
**Источник:** https://github.com/henrydaum/second-brain
**Суть:** Python (576⭐, MIT). Использует локальную файловую систему как базу для интеллекта, workflow-автоматизацию и LLM для выполнения задач через мультимодальные каналы. Топики: agentic-ai, workflow-automation, rag, orchestrator, multimodal. Обновлён 10 июля 2026.
**Применимость к БМ:** Концепция «агент как ОС» пересекается с LifeOS-архитектурой BM. Python + MIT — легко адаптировать. Меньше звёзд, но свежая идея.
