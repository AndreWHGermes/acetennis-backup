# Реестр компонентов системного промпта Hermes Agent

## Полный стек промпта (9 компонентов)

Согласно `memory-hygiene` skill, системный промпт собирается из 9 компонентов:

| № | Компонент | Объём | Влияние агента |
|---|-----------|-------|----------------|
| 1 | Persona — правила поведения, личность агента | ~15 КБ | ❌ системное |
| 2 | Environment — OS, Python, директория, профиль | ~1 КБ | ❌ системное |
| 3 | **USER.md** — профиль пользователя | ~2-9 КБ | ✅ сжимаю |
| 4 | **MEMORY.md** — факты, инструменты, проекты | ~3-100 КБ | ✅ сжимаю |
| 5 | Skills index — список всех скиллов (имена + описания) | ~8 КБ | ❌ системное |
| 6 | Tool schemas — JSON-описания 200+ инструментов | большой | ❌ системное |
| 7 | Conversation history — сжатая история сессии | растёт | компрессия |
| 8 | RAG prefetch — векторный поиск по памяти | переменный | ❌ автомат |
| 9 | **Active skills** — загруженные скиллы | их содержимое | ✅ управляю |

---

## 1. КОНФИГУРАЦИОННЫЕ ФАЙЛЫ

### `~/.hermes/config.yaml`
**Путь:** `/root/.hermes/config.yaml`
**Размер:** 600 байт
**Содержание:** Настройка auxiliary.vision — кастомный провайдер для vision:
- provider: custom
- model: models/gemini-2.5-flash
- base_url: https://generativelanguage.googleapis.com/v1beta/openai/
- api_key: из GOOGLE_API_KEY
- timeout: 120

### `.env`
**Путь:** `/opt/data/.env`
**Размер:** 733 байта (защищён от прямого чтения)
**Содержание:** Переменные окружения для Hermes Gateway

---

## 2. ПАМЯТЬ И ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ

### `/opt/data/memories/USER.md`
**Размер:** 2090 байт (2.0 КБ)
**Блоки:**
- **💬 Коммуникация:** кратко, факты + вывод, вопрос жирным в конце. Требует чётких статус-апдейтов. Без «понял»/«попробую».
- **Фёдор (Федор):** участник команды, WordPress/Gutenberg. Предпочитает командные ревью.
- **📌 Структура топиков:** правила для супергруппы (Топик 1189 = WordPress, Топик 11 = техпроблемы).

### `/opt/data/memories/MEMORY.md`
**Размер:** 8856 байт (8.9 КБ)
**Блоки:**
- 📌 Правила топика 1189 (WordPress)
- 🖥 Сервер (хост, Docker, Caddy, лимиты)
- 🔧 TokenDance/EastAI конфигурация (ключи, модели, URL)
- 👥 Команда и мультиагентная работа
- 🔄 Конфиг, vision настройка, Swiper баги
- 🎯 Протокол Critic, триггеры команды

---

## 3. АКТИВНЫЕ СКИЛЛЫ (64 шт.)

### Системные скиллы (категория autonomous-ai-agents)
| Скилл | Описание |
|-------|----------|
| **google-services** | Google OAuth 2.0 для агентов (Gmail, Drive, Calendar) |
| **hermes-agent** | Configure, extend, contribute to Hermes Agent. v2.1.0 |
| **multi-agent-router** | Оркестрация мультиагентной команды — Hermes как секретарь |

### Системные скиллы (категория devops) — КЛЮЧЕВЫЕ ДЛЯ ПРОМПТА
| Скилл | Описание |
|-------|----------|
| **agent-routing** (v2.0.0) | Маршрутизация запросов к агентам. 2 режима: супергруппа (полный pipeline) / DM (прямая). Обязательные system-report.py перед каждым ответом |
| **agent-self-improvement** | Система рейтингов + самообучение агентов (EMA α=0.1) |
| **agent-web-authentication** | 3-слойная архитектура доступа к вебу (OAuth → PC Bridge → Proxy) |
| **engineering-culture** | Философия принятия решений. 3 директивы, 10 законов, Uncertainty Check, Decision Context, Engineering Oath |
| **hdsp-protocol** (v1.0) | Hermes Distributed System Protocol — распределённая система узлов (Core + PC) |
| **memory-hygiene** (v3.1.0) | Структура USER.md/MEMORY.md, полный стек промпта, curator, skills optimizer |
| **multi-agent-system** (v2.0.0) | **УМБРЕЛЛА** — вобрал: multi-agent-router, agent-routing, agent-self-improvement, agent-profile-management. Двухрежимная архитектура |
| **supergroup-team-protocol** | Динамический протокол командной работы. 3-уровневая архитектура. Векторное голосование (fastembed 384-dim) |
| **self-development-cycle** | Каждый выполненный запрос улучшает систему. Execution Record JSON, Meta-Agent как offline analytics |
| **vector-agent-weighting** | Взвешивание агентов через fastembed cosine similarity без LLM |
| **hermes-extension-patterns** | Расширение Hermes без изменения кода: JSON state, profiles, HITL, cron-driven infra |
| **hermes-context-diagnostics** | Диагностика потери контекста — cache eviction, state.db, OOM, session reset |
| **hermes-backup** | Бэкапы state.db, sessions, config, memory |
| **agent-profile-management** | SOUL.md структура, role consolidation, lifecycle |
| **model-selector** | Автовыбор модели под задачу |
| **agent-routing** | Маршрутизация к агентам по intent из естественного языка |

### Остальные devops скиллы (15 шт)
daily-cron-reporting, fixic, infrastructure-reconnaissance, linux-memory-diagnostics, master-keys, scout, server-dashboard, ssh-from-container, static-content-serving, system-audit, system-resilience, wordpress-docker, agent-profile-management, daily-cron-reporting

### Остальные категории (software-development — 16 шт, creative — 2, social-media — 2, mlops — 4,  и др.)
constraint-scheduling-optimization, design-quality-standards, design-quality-system, gutenberg-block-development, icon-sourcing, image-generation, image-processing, image-processing-setup-and-fallback, image-sourcing, landing-page-design, marketplace-analytics, page-builder-selection, simplify-code, static-multipage-site-builder, telegram-message-format, vision-provider-configuration, web-dashboard-development, wordpress-gutenberg-blocks, wordpress-ops, wordpress-theme-development, design-prototyping, ideation, telegram-mtproto, telegram-table-image, audiocraft-audio-generation, evaluating-llms-harness, rag-memory, segment-anything-model, serving-llms-vllm, vision-tokendance, petdex, computer-use, marketplace-product-content, server-cleanup

---

## 4. ПРОТОКОЛЫ (СИСТЕМНЫЕ)

### supergroup-team-protocol (Динамический протокол командной работы)
**Путь:** `/opt/data/skills/devops/supergroup-team-protocol/SKILL.md`
**Суть:**
- 3-уровневая архитектура: Управление → Контроль → Исполнение
- Вместо жёсткой цепочки — Векторное голосование (fastembed 384-dim) → Team Assembly → Pipeline
- Каждое сообщение → векторное голосование → сбор команды
- Использует vector-vote.py (fastembed, без LLM)

### agent-routing (Маршрутизация запросов)
**Путь:** `/opt/data/skills/devops/agent-routing/SKILL.md`
**Суть:**
- 2 режима: Supergroup (полный pipeline) / DM (прямой или single-agent)
- Обязательный system-report.py перед каждым ответом в супергруппе
- 4-фазный протокол: Фаза 0 (⏳) → Фаза 1 (⚖️ голосование) → Фаза 2/3 (агенты) → Фаза 4 (🏁 финал)
- 14 агентов с SOUL.md в `/opt/data/profiles/`

### hdsp-protocol (Hermes Distributed System Protocol v1.0)
**Путь:** `/opt/data/skills/devops/hdsp-protocol/SKILL.md`
**Суть:**
- Единая распределённая система из 2 узлов: Hermes Core (планирование, LLM, генерация) и Hermes PC (файловая система, Windows)
- Capability First — задачи по возможностям, не по устройству
- Task Queue, Heartbeat (30 сек), Shared Memory

### multi-agent-system (Умбрелла — объединяет 4 скилла)
**Путь:** `/opt/data/skills/devops/multi-agent-system/SKILL.md`
**Вобрал:** multi-agent-router, agent-routing, agent-self-improvement, agent-profile-management
**Суть:**
- Двухрежимная архитектура: Orchestrator (DM) / Gateway (Supergroup)
- Маршрутизация через delegate_task с SOUL.md
- 10+ агентских профилей
- Система рейтингов и самореферралов

### engineering-culture (Engineering Culture — Hermes 2.0)
**Путь:** `/opt/data/skills/devops/engineering-culture/SKILL.md`
**Суть:**
- 3 стратегические директивы: Decision System, Discipline, 10 Engineering Laws
- 4 сущности: Decision → Hypothesis → Experiment → Rule
- Uncertainty Check Protocol (перед каждым pipeline)
- Decision Context Format (known, unknown, assumed, could have checked, why_not)
- Meta-Agent = offline analytics (не user-facing)

### self-development-cycle (Self-Development Cycle)
**Путь:** `/opt/data/skills/devops/self-development-cycle/SKILL.md`
**Суть:**
- Каждый запрос делает систему лучше
- Post-Task: Reflect → Record → Learn → Detect → Recommend
- Execution Record JSON как центральная структура данных
- RAG как обязательный слой pipeline
- Meta-Agent запускается cron (еженедельно)

### vector-agent-weighting
**Путь:** `/opt/data/skills/devops/vector-agent-weighting/SKILL.md`
**Суть:**
- Взвешивание через fastembed cosine similarity
- Каждый агент имеет вектор экспертизы (8 expertises)
- Результаты → pipeline DAG (вес > 70 = активен)
- Critic + Synthesizer = всегда активны (×1.2)

---

## 5. SOUL.md ФАЙЛЫ АГЕНТОВ (16 шт)

| Агент | Путь | Размер | Роль |
|-------|------|--------|------|
| **Hermes (root)** | `/opt/data/SOUL.md` | 513 B | Базовая персона агента |
| **Meta-Agent** | `/opt/data/profiles/meta-agent/SOUL.md` | ~19.5 KB | Архитектор развития системы |
| **Architect Agent** | `/opt/data/profiles/architect-agent/SOUL.md` | ~12.5 KB | Проектирование стека и архитектуры |
| **Business Assistant** | `/opt/data/profiles/business-assistant/SOUL.md` | ~16 KB | Product Manager, ЦА, JTBD |
| **Critic** | `/opt/data/profiles/critic/SOUL.md` | ~21 KB | 3-слойная система оценки качества |
| **Synthesizer** | `/opt/data/profiles/synthesizer/SOUL.md` | ~11 KB | Сборщик + Quality Gate + право вето |
| **Designer** | `/opt/data/profiles/designer/SOUL.md` | ~32 KB | Conversion Design |
| **Chief Programmer** | `/opt/data/profiles/chief-programmer/SOUL.md` | ~17 KB | Код, вёрстка |
| **Scout** | `/opt/data/profiles/scout/SOUL.md` | ~19 KB | Исследования, Reference Discovery |
| **Copywriter** | `/opt/data/profiles/copywriter/SOUL.md` | ~18.5 KB | Revenue Copywriter |
| **Keeper** | `/opt/data/profiles/keeper/SOUL.md` | ~12.5 KB | Летописец, Golden Library |
| **Master Keys** | `/opt/data/profiles/master-keys/SOUL.md` | ~16 KB | Security Officer + Port Manager |
| **RLM Analyst** | `/opt/data/profiles/rlm-analyst/SOUL.md` | ~15 KB | CFO системы, юнит-экономика |
| **Growth Agent** | `/opt/data/profiles/growth-agent/SOUL.md` | ~14 KB | Director of Growth |
| **Image Artist** | `/opt/data/profiles/image-artist/SOUL.md` | ~18 KB | Художник, AI-генерация |
| **Marketplace Agent** | `/opt/data/profiles/marketplace-agent/SOUL.md` | ~4.4 KB | Ozon/WB аналитик |

---

## 6. ИНФРАСТРУКТУРНЫЕ КОМПОНЕНТЫ ПРОМПТА

### RAG (ChromaDB + fastembed)
- Адрес: localhost:8769
- Используется: перед каждой задачей (lookup) и после (save)
- Неймспейсы: meta-agent, architect-agent, business-assistant, chief-programmer, scout, copywriter, keeper, master-keys, rlm-analyst, growth-agent, critic, synthesizer, designer

### Curator системы скиллов
- Путь: `/opt/data/skills/.usage.json` — статистика использования
- Путь: `/opt/data/skills/.curator_state` — состояние куратора
- Команда: `hermes curator run` (очищает неиспользуемые агентские скиллы)

### Skills Optimizer
- Путь: `/opt/data/scripts/skills-optimizer.py`
- Cron: каждый ПН 5:00
- Отключает неиспользуемые скиллы через config.yaml

### Скрипты и тулы, упоминаемые в протоколах
| Инструмент | Путь | Назначение |
|------------|------|------------|
| system-report.py | `/opt/data/tools/system-report.py` | Системный отчёт перед ответом |
| reporting-gate.py | `/opt/data/tools/reporting-gate.py` | Классификация запроса (pipeline/direct) |
| priority-vote.py | `/opt/data/tools/priority-vote.py` | TF-IDF голосование (без LLM) |
| pipeline-report.py | `/opt/data/tools/pipeline-report.py` | 4-фазный pipeline |
| vector-vote.py | `/opt/data/tools/vector-vote.py` | Векторное голосование (fastembed) |
| rating-system.py | `/opt/data/tools/rating-system.py` | Рейтинги агентов (EMA α=0.1) |
| playbook-engine.py | `/opt/data/tools/playbook-engine.py` | Organizational Playbook |
| auto-self-improve.py | `/opt/data/tools/auto-self-improve.py` | Самоулучшение агентов |
| rag-query.py | `/opt/data/tools/rag-query.py` | RAG поиск знаний |
| learning-task.py | `/opt/data/tools/learning-task.py` | Создание Learning Task |
| port-manager.py | `/opt/data/tools/port-manager.py` | Управление портами |
| google-tools.py | `/opt/data/tools/google-tools.py` | Gmail/Drive/Calendar/Docs/Sheets |
| cloud-code.py | `/opt/data/tools/cloud-code.py` | Генерация кода через DeepSeek |
| image-gen.py | `/opt/data/tools/image-gen.py` | AI-генерация изображений |
| icon-sourcing.py | `/opt/data/tools/icon-sourcing.py` | SVG-иконки (семантический поиск) |

---

## 7. ОБЩАЯ СХЕМА СБОРКИ ПРОМПТА

```
                         ┌─────────────────────┐
                         │   LLM (DeepSeek V4)  │
                         └──────────┬──────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │        System Prompt           │
                    │    (собирается Hermes Core)    │
                    └───────────────┬───────────────┘
                                    │
     ┌──────────┬──────────┬────────┼────────┬──────────┬──────────┐
     │          │          │        │        │          │          │
     ▼          ▼          ▼        ▼        ▼          ▼          ▼
 ┌───────┐ ┌────────┐ ┌────────┐ ┌────┐ ┌───────┐ ┌────────┐ ┌────────┐
 │Persona│ │Environment│ │USER.md │ │MEM │ │Skills │ │ Tools  │ │Conversa-│
 │(~15KB)│ │  (~1KB) │ │(~2KB)  │ │ORY │ │Index  │ │Schemas │ │tion Hist│
 │систем.│ │ систем. │ │  наше  │ │(~9K)│ │(~8KB) │ │(>200)  │ │(растёт) │
 └───────┘ └────────┘ └────────┘ └────┘ └───────┘ └────────┘ └────────┘
                                     │
                                     ▼
                              ┌──────────────┐
                              │  Active Skills│
                              │  (загруженные)│
                              │  - agent-     │
                              │    routing    │
                              │  - supergroup-│
                              │    team-prot  │
                              │  - memory-    │
                              │    hygiene    │
                              │  + по задаче  │
                              └──────────────┘

**На что Hermes может влиять (из протокола memory-hygiene):**
1. USER.md — сжимать/чистить
2. MEMORY.md — сжимать/чистить
3. Active skills — выбирать какие загружать
```

---

## ИТОГО: Полный реестр

| Категория | Количество | Из них ключевых для промпта |
|-----------|-----------|------------------------------|
| Конфиг-файлы | 2 (config.yaml + .env) | config.yaml (vision routing) |
| Файлы памяти | 2 (USER.md + MEMORY.md) | ОБА |
| Скиллы | 64 | ~10 (key protocols) |
| Протоколы | 6 | supergroup-team-protocol, agent-routing, hdsp-protocol, multi-agent-system, engineering-culture, self-development-cycle |
| SOUL.md агентов | 16 | Все 16 (root + 15 profiles) |
| Инфраструктурные утилиты | ~20 скриптов+тулов | RAG, curator, priority-vote, rating-system |
| Всего файлов, влияющих на промпт | **~110** | ~30 непосредственно |
