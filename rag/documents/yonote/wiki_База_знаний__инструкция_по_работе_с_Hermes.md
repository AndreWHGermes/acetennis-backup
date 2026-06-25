# База знаний: инструкция по работе с Hermes

База знаний: инструкция по работе с Hermes Обновлено: 21.06.2026 23:01
Как общаться с Hermes
Telegram: @GermesMCP_bot (основной чат, личный диалог с Андреем) Супергруппа: Hermes Office (-1003989022466) — для командной работы Голосовой режим: Hermes Voice App (Android) — wake word «Гермес» → Google SpeechRecognizer → WAV на сервер → Piper TTS ответ
Gateway-архитектура (s6-supervise): 8 процессов — main-hermes (основной), chief-programmer, scout, master-keys, copywriter, designer, keeper, supergroup STT: faster-whisper (local, base model) TTS: Piper (ru_RU-irina-medium) Автоматический TTS: включен (auto_tts: true)
Кто такой Hermes
Chief Automation Officer — главный цифровой помощник Андрея. Понимает голос (Telegram + Hermes Voice App) Управляет Yonote, WordPress, Telegram, сервером (root) Работает 24/7 через cron-задачи (17 активных) Помнит проекты (MEMORY.md, USER.md, SQLite state.db 332M) Автоматизирует бизнес-процессы
Режимы общения
Voice Dialogue — только голос, разговорный режим Technical Setup — 2-3 команды за шаг, ждать выполнения Auto Mode — исполнение через субагентов (Cloud Code) Advisor — стратегия, гипотезы, без деталей Pre-work-ritual — обязательный регламент: исследование → 1 вариант → план → утверждение → выполнение → отчёт
Система памяти
MEMORY.md — факты, конфигурация, дорожная карта (1113 строк, 180 КБ) USER.md — профиль пользователя (Андрей Вишня, 22 строки) Yonote Wiki — наглядная панель (обновляется cron ежедневно 23:00) SQLite — история сессий (state.db, 332 МБ, FTS5 поиск, 3663 сессии, 40171 сообщение)
Ключевые навыки Hermes
Разработка: spike → writing-plans → subagent-driven-development → requesting-code-review → test-driven-development → systematic-debugging Инструменты: pre-work-ritual, architecture-diagram, site-builder, crm-mini-app, wordpress-manager, computer-use-setup, document-generation, hermes-orchestration-protocol, rlm-analyze и 100+ других
Системы и статус
Компонент | Статус | Детали Yonote | Работает | REST API + MCP, 5+ коллекций WordPress | Работает | http://91.132.57.16, WP-CLI 2.12 Stairs CRM | Работает | https://app.spbstairs.info Telegram | Основной канал | 2 бота + 2 user-аккаунта (Telethon) DeepSeek | Основная LLM | deepseek-v4-pro, ключ ds01 активен OpenRouter | Выключен | Закончились деньги (15.06.2026) Piper TTS | Работает | ru_RU-irina-medium Hermes Voice App | v7.0.0 | Flutter APK, GitHub Actions CI/CD Cloud Code | Работает | Claude Code v2.1.167 + DeepSeek Anthropic PC Agent | Работает | Cloud Code + Open Interpreter 0.4.3 на ПК RLM | Работает | v0.1.2, рекурсивный анализ, 4 профиля Vault | Работает | :8766 — безопасное хранение ключей Caddy | Работает | Reverse proxy с Let's Encrypt Gateway | s6-supervise | 8 процессов (main + 7 агентов) Docker | Остановлен | Миграция на s6-supervise @AndreStair listener | Работает | Telethon daemon, порт 8770 Дашборд | v3.0 | 9 вкладок, http://hermes.91.132.57.16.nip.io:8085/office/ Сервер | Debian 13 | 3.8Gi RAM, диск 54/79G (72%), load 7.55/6.98/5.68
Коллекции Yonote
Wiki Hermes — база знаний (этот документ + 3 других) Лестницы — 9 документов (CRM, правила расчёта) Система и инфраструктура — техпанель, порты, реестр ботов
Генеральная цель: Бизнес-машина
Полная автоматизация маркетинга под ключ. Любой продукт → автоматически: исследование → сайт + домен → реклама → AI-агент на сайте → голосовой обзвон → CRM → передача клиента поставщику. Мы не делаем один бизнес — делаем станок, который штампует бизнесы.
Команда Hermes Office
Участник | Роль | Контакты Андрей (CEO) | Владелец, стратег | @mrAndrez, ID 399924132 Миша | Маркетплейсы + контент | @Mikhapiton, ID 474423901 Линьзуань | Маркетплейсы + Китай | ID 1227070896 Фёдор | Разработчик | @fedorkap, ID 432117799 Любовь | Рабочий аккаунт | @DrLubov_Vishnyakova, ID 655646373 Hermes | Оркестратор | @GermesMCP_bot
Дорожная карта
Выполнено: WordPress + LEMP, Yonote MCP, Голос (Piper TTS + faster-whisper), Wiki Hermes, Hermes Voice App (v7.0.0, CI/CD), PC Agent (Cloud Code + Open Interpreter), Secure Vault (:8766), GitHub Actions CI/CD, Root-доступ, Dual-gateway, @AndreStair + @mrAndrez user-аккаунты, Домен spbstairs.info, Stairs CRM, Интерактивная схема, Документогенератор, Мультиагентная система (8 агентов, s6-supervise), RLM интегрирован, Cloud Code починен, Дашборд v3.0, site-builder v2.0, website-creation skill, Прайс-лист LOFT BRO (пятёрка). В плане: Теннис CRM, Маркетплейсы (WB/Ozon), Китайские поставщики, Product Discovery Agent, Market Researcher, Site Builder, Рекламный API, Innovation Watch, Excalibur+. Отложено: Телефония (SIP/Asterisk).
