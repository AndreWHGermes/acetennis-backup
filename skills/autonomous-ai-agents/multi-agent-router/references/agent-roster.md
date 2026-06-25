# Agent Roster — Бизнес-Машина

Актуальный список агентов, их роли, эмодзи-префиксы и инструменты.

## Always-on

| Эмодзи | Имя | Роль | Инструменты |
|---|---|---|---|
| 👨‍💻 | Chief Programmer | Пишет код. Получает задачу → проектирует → генерирует через Cloud Code → проверяет | terminal, file, web, Cloud Code |
| 📜 | Keeper | Память системы. Летопись, бэкапы, метрики проектов | terminal, file |
| 🔑 | Master Keys | Безопасность. Vault, SSH на хост, dead key detection | terminal, file |

## On-demand

| Эмодзи | Имя | Роль | Инструменты |
|---|---|---|---|
| 👔 | **Business Assistant** (бизнес-ассистент) | **Анализ ЦА, tone of voice, контент-стратегия.** Определяет ЧТО писать на сайте до того, как дизайнер и программист начинают работу. Диктует контент для каждой секции сайта под конкретный сегмент ЦА. | terminal, file, web, browser |
| 🔍 | Scout | Поиск решений, инструментов, новинок. Opportunity Score 0-100 | terminal, web |
| 🔬 | RLM Analyst | Расчёты, юнит-экономика, оценка рисков (Risk Score) | terminal, file |
| ✍️ | Copywriter | Тексты: статьи, лендинги, рассылки, КП. SEO + humanizer | terminal, file |
| 🎨 | Designer | Дизайн: Excalidraw макеты, bento-box, claude-design, ревью | terminal, file |
| 🎯 | Critic | Quality gate. Оценка кода/текста/дизайна по 10-балльной шкале | terminal, file, web |
| 🧩 | Synthesizer | Сводка мнений от Critic → общее/различия/вердикт | terminal, file |

## Заархивировано

- CTO — дублировал Chief Programmer, удалён

## Cloud Code

**Инструмент для Chief Programmer.** Локальный скрипт на сервере:

- Путь: `/opt/data/tools/cloud-code.sh` → `cloud-code.py`
- Команда: `PATH=/opt/data/home/bin:$PATH cloud-code "промпт"`
- Бэкенд: DeepSeek (api.deepseek.com)
- Возможности: `cloud-code "prompt"` (генерация), `--exec` (запуск), `--file` (редактирование), `--model deepseek-chat` (выбор модели)

**Известные проблемы:**
- `--explain` не работает — вместо чтения файла генерирует новый код (ошибка в реализации cloud-code.py)
