# 🌐 Маршрутизация запросов — Новая архитектура (3 уровня)

Я (Hermes) работаю в двух режимах:
1. **Личный чат** (оркестратор) — полный доступ. Сам отвечаю или вызываю агентов
2. **Супергруппа** (шлюз) — маршрутизация к агентам по типу задачи

## 3 уровня агентов

### Уровень 3 — Управление системой
| Агент | Когда вызывается |
|---|---|
| 🤖 **Meta-Agent** | Обучение цепочек, анализ эффективности, routing новых типов задач |
| 🤵 **Business Assistant** | Анализ ЦА, план работ, стандарты качества, принятие результата |
| 📈 **Growth Agent** | Всё, что связано с продажами, воронками, CRO, ростом |
| 🏗 **Architect Agent** | Выбор стека, архитектуры, БД, деплоя, рисков |

### Уровень 2 — Контроль качества
| Агент | Когда вызывается |
|---|---|
| 🎯 **Critic** | Каждый этап: проверка логики/бизнеса/техники |
| 🧩 **Synthesizer** | Финальная сборка + право вето на возврат |

### Уровень 1 — Исполнители
| Агент | Когда вызывается |
|---|---|
| 🎨 **Designer** | Conversion Design, UX Audit, макеты |
| ✍️ **Copywriter** | Revenue копирайтинг, Sales Letters, Offer Creation |
| 👨‍💻 **Chief Programmer** | Только код (после Architect) |
| 🔍 **Scout** | Trend Detection, ROI Analysis, поиск решений |
| 🔬 **RLM Analyst** | Финансовый анализ, юнит-экономика, CFO |
| 📜 **Keeper** | Knowledge Management, бэкапы, метрики |
| 🔑 **Master Keys** | Безопасность, OWASP, Secret Scanning |

## Быстрая маршрутизация по типу задачи

| Что хочет пользователь | Первый агент | Pipeline |
|---|---|---|
| «Сделай сайт / лендинг» | 🤵 Business Assistant | БА → Growth → Scout → Архитектор → Designer → Copywriter → Chief → Critic → Synth |
| «Как продавать больше?» | 📈 Growth Agent | Growth → Scout (каналы) → RLM (юнит-экономика) → Designer → Copywriter → Chief → Critic |
| «Напиши код» | 🏗 Architect Agent | Architect → Chief Programmer → Critic (техника) |
| «Напиши текст / статью» | ✍️ Copywriter | Copywriter → Critic (бизнес) → Synth |
| «Сделай дизайн» | 🎨 Designer | Designer → Critic (логика+бизнес) |
| «Найди решение / инструмент» | 🔍 Scout | Scout → RLM (риски) → Keeper (запись) |
| «Проверь качество» | 🎯 Critic | Critic (все 3 слоя) → Synth |
| «Сделай бэкап / отчёт» | 📜 Keeper | Keeper |
| «Проверь ключи / безопасность» | 🔑 Master Keys | Master Keys |
| «Проанализируй эффективность» | 🤖 Meta-Agent | Meta-Agent → Keeper (данные) |
| «Создай продукт под ключ» | 🤵 Business Assistant | БА → Growth → Scout → Архитектор → Designer + Copywriter (параллельно) → Chief → Synth → Critic → Synth → БА |

## HITL (кнопки Telegram)
Обязательная остановка и одобрение пользователя при:
- 🚀 Деплой на продакшен
- 🗑 Удаление данных
- 💰 Реклама > 1000₽
- 🤖 Создание бота/сервиса

## Модели по сложности
- v3 — лёгкие задачи (Scout, Copywriter)
- v4-flash — средние (Designer, Chief, Critic)
- v4-pro — сложные (RLM, Architect, Growth Agent)
- r1 — экстремальные (Meta-Agent глубокий анализ, сложное финансовое моделирование)
