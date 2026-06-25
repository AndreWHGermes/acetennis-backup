# Полная карта инструментов и стандартов (июнь 2026)

## Инструменты (/opt/data/tools/)

| Инструмент | Назначение | Ключевые команды |
|---|---|---|
| pipeline-report.py | 4 фазы отчёта для задач | vote, status, progress, summary |
| reporting-gate.py | Классификация: задача/мета-вопрос | check "<текст>" --topic <ID> |
| system-report.py | Системный отчёт на ЛЮБОЕ сообщение | <topic_id> "<текст>" |
| priority-vote.py | TF-IDF голосование (0 LLM) | --json "текст" --topic <ID> |
| typing-indicator.py | Промежуточный статус при долгих операциях | send "текст" |
| rating-system.py | Рейтинги агентов, уроки, веса | agent/critic_score/record_lesson |
| auto-self-improve.py | Self-referral перед делегированием | --agent <id> --task "текст" |
| learning-task.py | Learning Tasks для Meta-Agent | create/list/resolve/status |
| weekly-audit.py | Еженедельный аудит системы | (cron ПН 10:00) |
| playbook-engine.py | Organizational Playbook (16 команд) | add_case/analyze/add_decision/add_prompt/add_experiment/update_goals/... |
| image-tool.py | Система изображений (Wikimedia, picsum) | --find --url --placeholder |
| cloud-code.py | Генерация кода DeepSeek | --file --explain --exec |
| auto-init-topic.py | Авто-инициализация новых топиков | <topic_id> [--name] |

## Стандарты (/opt/data/standards/)

| Документ | Суть |
|---|---|
| DESIGN_QUALITY_STANDARDS.md | 20 references, Design DNA, 6 anti-patterns, Conversion Score, World-Class DB |
| HERMES_QUALITY_FRAMEWORK.md | Top 10% criterion, good/bad result, final 5-point checklist (все агенты) |
| HERMES_CONTINUOUS_EXCELLENCE.md | Self-assessment 1-5, 3 questions, Reference Registries, Golden Library |
| META_AGENT_GOVERNANCE.md | 10 governance functions, Trust Score, Learning Tasks, weekly audit |
| ORG_PLAYBOOK_SYSTEM.md | Cases → Rules, Confidence Score, routing influence, Candidate Patterns |

## Конфиги (/opt/data/config/)

| Файл | Назначение |
|---|---|
| reporting-config.yaml | 8 топиков + defaults, триггеры задача/мета-вопрос |

## Базы данных

| Путь | Что хранит |
|---|---|
| /opt/data/playbook/rules.json | Playbook правила, кейсы, решения, промпты, эксперименты, KPI |
| /opt/data/chains.json | Цепочки агентов с рейтингами |
| /opt/data/state/agent_ratings.json | Рейтинги 13 агентов |
| /opt/data/state/learning_tasks.json | Learning Tasks (open/resolved) |
| /opt/data/golden-library/ | Golden Reference Library (sites, texts, architectures, etc.) |

## 3 уровня принятия решений (перед выдачей)

1. Знания агента
2. Актуальные исследования Scout
3. Playbook (коллективный опыт системы)

Противоречие → запросить дополнительную проверку.
