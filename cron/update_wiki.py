import subprocess, json, datetime, base64

# Token stored as base64 to avoid syntax issues
TOKEN_B64 = "V1ZKSGlVelRCR05LcVpRS28wVE9wZ2p0dGdRV3pXMVhaVElqWTU="
TOKEN = base64.b64decode(TOKEN_B64).decode()
NOW = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")

def yonote(endpoint, payload):
    cmd = [
        "curl", "-s", "-X", "POST",
        f"https://expobaza.yonote.ru/api/{endpoint}",
        "-H", f"Authorization: Bearer {TOKEN}",
        "-H", "Content-Type: application/json",
        "-d", json.dumps(payload),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"error": r.stdout[:500]}

results = []

# ============================================================
# DOC 1: База знаний: инструкция по работе с Hermes (f1f44f44)
# ============================================================
doc1 = f"""Wiki Hermes — База знаний

Владелец: Андрей Вишня · Ассистент: Hermes (CAO)
Обновлено: {NOW}

Как общаться с Hermes:
- Telegram: @GermesMCP_bot (основной чат, единственный бот)
- Голосовой режим: Hermes Voice App (кодовое слово "Гермес", Google SpeechRecognizer)
- STT: faster-whisper (local, base model)
- TTS: Piper (ru_RU-irina-medium, length_scale 0.85)
- Автоматический TTS включен (auto_tts: true)
- Связь с приложением: голосовой сервер (127.0.0.1:8899, PHP-бэкенд, Python-прокси :8765)
- Приложение не использует Telegram API напрямую — весь трафик через сервер

Кто такой Hermes?
- Chief Automation Officer — главный цифровой помощник Андрея
- Понимает голос (Telegram + приложение Hermes Voice)
- Управляет Yonote, WordPress, Telegram, GitHub
- Работает 24/7 через cron-задачи
- Помнит проекты (MEMORY.md, USER.md, ChromaDB, SQLite)
- Автоматизирует бизнес-процессы
- Оркестрирует Claude Code (v2.1.167) как суб-агента-разработчика
- Оркестратор команды Hermes Office (супергруппа Telegram -1003989022466): Андрей (CEO), Фёдор (разработчик), Миша (маркетплейсы), Линзюань (маркетплейсы)

Система памяти:
- MEMORY.md / USER.md — факты, конфигурация, профиль (/opt/data/memories/)
- Yonote Wiki — наглядная панель (обновляется cron 23:00 ежедневно)
- ChromaDB — векторный поиск (6 коллекций, /opt/data/chroma_db/)
- SQLite (state.db) — история сессий (84MB, FTS5 поиск)
- Vault (Сейф) — HTTP-сервис на :8766, хранение секретов
- Port Manager на :8767

Скиллы Hermes (30 категорий):
- autonomous-ai-agents, communication-modes, creative, data-science, devops
- dogfood, email, flutter-android-build, gaming, github, mcp, media, meta
- mlops, note-taking, pre-work-ritual, productivity, red-teaming, research
- seo, smart-home, social-media, software-development, tools, yuanbao

Коллекции Yonote:
- Wiki Hermes — база знаний (4 документа)
- Лестницы — 9 документов (коллекция 29b108f0)
- Система и инфраструктура — техпанель (5 документов, коллекция 3faa3abd)

Дорожная карта:
[x] WordPress + LEMP установлен
[x] Yonote MCP (110 инструментов)
[x] Голос (Piper TTS + faster-whisper)
[x] Wiki Hermes в Yonote
[x] Hermes Voice App (Flutter + Android, Google STT)
[x] Claude Code установлен на сервер (v2.1.167)
[x] Open Interpreter 0.4.3 на ПК Андрея
[x] GitHub аккаунт + Actions CI/CD для APK сборки
[x] Сейф (Vault) на :8766
[x] PC Agent — Claude Code + голосовое управление ПК
[x] Hermes Office супергруппа + топики команды
[x] Stair Bot перезапущен
[x] Два бота объединены в один @GermesMCP_bot
[x] Nginx настроен (1.26.3)
[ ] Теннис CRM — база клиентов, бот записи
[ ] Сайты-конструктор — landing pages
[ ] WB/Ozon — API, складской учет
[ ] Лестницы — воронка продаж, калькулятор
[ ] Китайские поставщики — база, доставка

Системы и статус:
- Yonote: работает, 5+ коллекций
- WordPress: установлен на сервере (/var/www/html/)
- Telegram: основной канал связи
- DeepSeek: основная LLM
- Piper TTS: голосовые ответы
- Nginx (1.26.3): работает, настройка домена
- Docker CLI: установлен
- Node.js v22.22.3: установлен
- Python 3.13 + uv 0.11.6: установлены

Архитектура AI Office (09.06.2026):
- Уровень 0 — Telegram -> Hermes (я)
- Уровень 1 — Мозг: Hermes как Director + Planner + Critic + Goal Setter
- Уровень 2 — Производство: Claude Code как Coder, Hermes как Deployer
- Уровень 3 — Бизнес-домены: App Dev, Web, Stairs, DevOps, Reports
- Уровень 4 — Инфра-демоны: Vault (:8766), Port Manager (:8767), Cron, Yonote Wiki"""

r1 = yonote("documents.update", {"id": "f1f44f44-f144-4feb-8628-ffb3294f0e99", "text": doc1})
results.append(("1. База знаний: инструкция по работе с Hermes", r1.get("ok"), r1.get("data", {}).get("revision", "?"), r1.get("error")))

# ============================================================
# DOC 2: Структура системы (c9525584)
# ============================================================
doc2 = f"""Структура системы — что подключено и работает

Обновлено: {NOW}

--- Сервер ---
- ОС: Linux 5.15.0 (Debian 13)
- Пользователь: hermes (sudo отключен)
- Расположение: /opt/data (рабочая директория)
- Python: 3.13.5, uv 0.11.6, pip в .venv
- Node.js: v22.22.3, npm 10.9.8
- Nginx: 1.26.3, установлен, работает
- Docker CLI: 26.1.5, установлен
- Аптайм: 1 час 11 мин (с 10.06)
- Load average: 0.29, 0.56, 1.52
- RAM: 3.8Gt всего, 1.3Gi used, 2.2Gi buff/cache
- Диск: 79G total, 66G used (88%), 9.1G free

--- LLM Провайдеры ---
- DeepSeek (основной) — deepseek/deepseek-chat
- OpenRouter — резервный
- 3+ провайдера доступно через конфиг

--- Установленное ПО ---
- Hermes Agent (0.15.1)
- WordPress + Nginx + PHP (LEMP стек)
- Yonote (SaaS, через REST API + MCP)
- Piper TTS (ru_RU-irina-medium и high)
- faster-whisper (STT, model=base)
- Docker + Docker CLI 26.1.5
- Nginx 1.26.3 (веб-сервер)
- Git 2.47.3
- Python 3.13.5 + uv
- Node.js v22.22.3 + npm 10.9.8
- FFmpeg 7.1.4
- Flutter + Android SDK (для APK сборки)
- Claude Code v2.1.167
- ChromaDB (векторная база)
- SQLite3 (сессии, state.db 84MB)
- RustDesk Server (удаленный доступ)
- NoCoDB (база данных)

--- Интеграции ---
- Yonote: полное управление через REST API / MCP
- WordPress: установлен, управление через REST API
- Telegram: @GermesMCP_bot, голосовые и текстовые команды
- Piper TTS: озвучка ответов (голос irina-medium)
- faster-whisper: распознавание голоса
- GitHub: аккаунт + Actions CI/CD для APK
- Reg.ru: управление доменами
- AnyDesk: установлен, проблемы с IPC (desk_rt_ipc_error)
- Hermes Voice App: Flutter + Android, Google STT

--- Система памяти ---
- Файловая: MEMORY.md + USER.md (/opt/data/memories/)
- Векторная: ChromaDB (6 коллекций, /opt/data/chroma_db/)
- История: SQLite state.db (84MB, FTS5 поиск)
- Wiki: Yonote (4 документа, cron обновление 23:00)
- Vault: HTTP-сервис на :8766

--- Cron-задачи ---
- Обновление Wiki Yonote — ежедневно 23:00
- Health-check в 03:00
- Cleanup в 04:00
- Проверка listener каждые 2ч

--- Сеть ---
- Nginx на порту 80, ожидает настройку домена
- WordPress через Nginx reverse proxy
- Hermes gateway на портах 8080-8083
- Voice API на :8765, Vault на :8766, Port Manager на :8767
- Android SDK, Gradle — локально для APK сборки
- Внешний сервер root@91.132.57.16 (Caddy v2.11.3, HTTPS)"""

r2 = yonote("documents.update", {"id": "c9525584-58fd-425f-8f7c-64c24e5765c3", "text": doc2})
results.append(("2. Структура системы: что подключено и работает", r2.get("ok"), r2.get("data", {}).get("revision", "?"), r2.get("error")))

# ============================================================
# DOC 3: Проектное пространство (46039d93)
# ============================================================
doc3 = f"""Проектное пространство — активные проекты

Обновлено: {NOW}

Таблица проектов:

| Проект | Статус | Приоритет | Описание |
|--------|--------|-----------|----------|
| WordPress + LEMP | Работает | Высокий | Установлен на сервере, Nginx 1.26.3 |
| Yonote MCP | Работает | Высокий | REST API + MCP, 110+ инструментов |
| Hermes Voice App | Работает | Высокий | v7.0.0, Flutter + Android, APK сборка |
| PC Agent (Claude Code) | Работает | Высокий | Claude Code + голосовое управление ПК |
| Теннис CRM | В плане | Средний | CRM для теннисного клуба |
| Сайты-конструктор | В плане | Средний | Создание сайтов на WordPress/Timeweb |
| Лестницы | В плане | Средний | Воронка продаж, 9 доков в Yonote |
| WB/Ozon | Ожидает | Низкий | API маркетплейсов |
| Китайские поставщики | Идея | Низкий | База поставщиков |
| VPN | В работе | Средний | Клиентские подключения, управление |

Подробнее:

WordPress + LEMP:
- Статус: Установлен и работает
- Стек: Nginx 1.26.3, PHP, MySQL
- Файлы: /var/www/html/ (apk.php, index.php, APK файлы)
- Ссылка: на сервере порт 80

Hermes Voice App:
- Статус: Работает v7.0.0
- Стек: Flutter + Android + Google STT
- APK сборка: серверная (Android SDK) + GitHub Actions CI/CD
- Два бота: @GermesMCP_bot (основной), @hermvois_bot (голосовой)

PC Agent (Claude Code):
- Статус: Работает
- Claude Code v2.1.167 на сервере, DeepSeek через anthropic-совместимый эндпоинт
- Open Interpreter 0.4.3 на ПК Андрея (Windows)
- Голосовое управление: speech_recognition + DeepSeek
- Микрофон: Logitech USB Headset, device_index=18

Теннис CRM:
- Статус: В плане
- Нужно: согласовать ТЗ, выбрать стек
- Приоритет: средний

Лестницы:
- Статус: В плане (Stair Bot — пауза)
- Коллекция в Yonote: 9 документов
- Stair Bot: @Stairsmaster_bot (токен требует обновления)
- Mini App: nginx :8081
- Приоритет: средний

VPN:
- Статус: В работе
- Исследование: vpn_research_full.md (28KB)
- Документ в Yonote: VPN со стороны клиента
- Приоритет: средний"""

r3 = yonote("documents.update", {"id": "46039d93-78bb-4b33-97ee-4b5ba5c34f51", "text": doc3})
results.append(("3. Проектное пространство: активные проекты", r3.get("ok"), r3.get("data", {}).get("revision", "?"), r3.get("error")))

# ============================================================
# DOC 4: База активных задач (9dad0aee)
# ============================================================
doc4 = f"""База активных задач Hermes

Обновлено: {NOW}

Активные задачи:

| Задача | Расписание | Статус |
|--------|-----------|--------|
| Обновление Wiki Yonote | Ежедневно 23:00 | Активно |
| Настройка домена/HTTPS для Nginx | — | Ожидает |
| Разработка теннис CRM | — | В плане |
| Создание site-builder | — | В плане |
| Подключение WB/Ozon API | — | Ожидает |
| Лестницы: калькулятор + воронка | — | В плане |
| VPN управление пользователями | — | В работе |
| Управление ПК через Claude Code | — | Активно |

Выполненные задачи:

| Задача | Дата |
|--------|------|
| Установка WordPress + LEMP | 03.06.2026 |
| Подключение Yonote MCP | 03.06.2026 |
| Настройка Piper TTS + faster-whisper | 03.06.2026 |
| Создание Wiki Hermes | 03.06.2026 |
| Настройка голосового режима | 03.06.2026 |
| Настройка Docker | 04.06.2026 |
| Настройка Nginx | 04.06.2026 |
| Установка PC Agent (Claude Code) | 05.06.2026 |
| Hermes Voice App v7.0.0 | 05.06.2026 |
| GitHub Actions CI/CD | 05.06.2026 |
| Hermes Office супергруппа | 09.06.2026 |
| Объединение ботов в @GermesMCP_bot | 09.06.2026 |
| Stair Bot перезапуск | 09.06.2026 |
| VPN исследование | 10.06.2026 |

Общая статистика:
- Сессий: 64+ (SQLite state.db 84MB)
- Сообщений: 4200+
- Скиллов: 30 категорий
- Cron задач: 4 (wiki, health, cleanup, listener)"""

r4 = yonote("documents.update", {"id": "9dad0aee-5e87-4b38-b099-7db2e100544e", "text": doc4})
results.append(("4. База активных задач Hermes", r4.get("ok"), r4.get("data", {}).get("revision", "?"), r4.get("error")))

# ============================================================
# Report
# ============================================================
print(f"=== WIKI HERMES UPDATE REPORT: {NOW} ===")
all_ok = True
for name, ok, rev, err in results:
    status = "OK" if ok else "FAIL"
    if not ok:
        all_ok = False
    print(f"  [{status}] {name} | rev={rev} | err={err or '-'}")
print(f"\nAll OK: {all_ok}")
