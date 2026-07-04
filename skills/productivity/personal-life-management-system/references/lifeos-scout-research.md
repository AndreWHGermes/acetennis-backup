# LifeOS — Результаты разведки Скаута

**Дата:** 2026-07-03
**Режим:** Mode C — Active Solution Research
**Задача:** Найти готовые self-hosted open-source решения для персонального управления жизнью (задачи + финансы + приоритеты + агент)

## Ключевые выводы

Готового решения «всё в одном» **не существует**. Ни один проект не покрывает одновременно: задачи (kanban), финансы, матрицу приоритетов, граф зависимостей, интеграцию с AI-агентом. Все решения покрывают 1-2 области из 5.

## Оценённые кандидаты

### Task-менеджеры

| Проект | ⭐ | Оценка |
|--------|---|--------|
| Seeder | 66 | ✅ MCP сервер встроен! Kanban, теги, приоритеты. Нет финансов. Self-hosted (Node/Cloudflare) |
| Vikunja | 4649 | ✅ Docker, Go, REST API, зрелый. Нет MCP, нет финансов |
| Plane.so | 53762 | ❌ Для команд, не для личного. Тяжёлый (Django) |
| Huly | — | ❌ Не на GitHub, доступен как SaaS |

### Финансовые менеджеры

| Проект | ⭐ | Оценка |
|--------|---|--------|
| Actual Budget | 3369 | ✅ Local-first, self-hosted, REST API. Нет задач. Красивый UI |
| Firefly III | 23885 | ✅ Мощный, PHP (стек БМ). Без задач |
| Maybe | 54296 | ❌ Ruby on Rails (не стек БМ) |

### Комплексные / LifeOS

| Проект | ⭐ | Оценка |
|--------|---|--------|
| PortOS | 23 | Дашборд для разработчика, AI агенты. Не для бытовых задач |
| personal-ai-os | 1 | Blueprint на Hermes. Требует сборки через Claude Code |
| HermesLifeOS | 1 | Расширение Hermes + Android. Требует доработки |

### Second Brain / Knowledge

| Проект | ⭐ | Оценка |
|--------|---|--------|
| AppFlowy | 73233 | Notion-like, Rust. Тяжёлый для простого дашборда |
| AFFiNE | 70031 | Notion+Miro. Скорее для знаний, не для задач |
| PortOS (atomantic) | 23 | Включает second brain + AI |

## Решение: custom LifeOS

Выбран **Путь Б** (свой дашборд) по причинам:
1. Пользователь хочет всё в одном интерфейсе
2. Стек (Python/FastAPI/SQLite) уже знаком
3. Полный контроль над интеграцией с агентом
4. Финансовый AI-советник — уникальная фича, которой нет в готовых решениях

## Методология поиска

Параметры GitHub API:
- `life+management+system+dashboard`
- `personal+task+manager+self-hosted`  
- `personal+finance+task+manager`
- `second+brain+self-hosted+dashboard`
- `lifeos+dashboard`

Прямые проверки ключевых проектов:
- go-vikunja/vikunja
- makeplane/plane
- AppFlowy-IO/AppFlowy
- toeverything/AFFiNE
- actualbudget/actual-server
- firefly-iii/firefly-iii
- maybe-finance/maybe
