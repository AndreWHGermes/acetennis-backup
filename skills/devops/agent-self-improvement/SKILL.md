---
name: agent-self-improvement
description: |
  Система рейтингов и самообучения агентов Бизнес-Машины.
  3 источника оценок → EMA-рейтинг → self-referral к Scout → уроки → weekly review.
  Агенты сами отслеживают свой рейтинг, записывают уроки и улучшаются.
tags: [ratings, self-improvement, self-referral, lessons, weekly-review, agent-training]
---

# Agent Self-Improvement — Рейтинги и самообучение агентов

## Overview

Система, в которой агенты получают оценки от Critic и пользователя, анализируют свои слабые места, обращаются к Scout за улучшением и записывают уроки.

## When to use this skill

- Настроить или починить систему рейтингов агентов
- Агент хочет узнать свой рейтинг
- Critic ставит оценку агенту
- Агент записывает урок после низкой оценки
- Нужно проверить, требуется ли агенту self-referral
- Запустить weekly review
- Проанализировать эффективность весовых конфигураций

## Components

| Компонент | Путь | Назначение |
|---|---|---|
| Agent ratings DB | `/opt/data/state/agent_ratings.json` | Рейтинги всех 13 агентов |
| Feedback history | `/opt/data/state/feedback_history.json` | Оценки пользователей по цепочкам |
| Weight history | `/opt/data/state/weight_history.json` | История голосований с весами |
| Lessons | `/opt/data/state/lessons.json` | Уроки, записанные агентами |
| Rating tool | `/opt/data/tools/rating-system.py` | Основной инструмент (CLI) |
| Auto self-referral | `/opt/data/tools/auto-self-improve.py` | Проверка перед делегированием |
| Weekly review | `/opt/data/scripts/weekly-self-review.py` | Еженедельный отчёт (cron: ПН 10:00) |

## 3 sources of ratings

### 1. Critic Score (0-10)

Critic оценивает каждого агента после выполнения этапа:

```bash
rating-system --agent designer --action critic_score --score 8.5 --context "Проверка макета"
```

Обновляет `critic_avg` по EMA (α=0.2). Если score < 5 → `consecutive_low++`.

### 2. User Score (1-5)

Пользователь оценивает результат всей цепочки:

```bash
rating-system --chain kitas_website_001 --action user_score --score 4 --comment "Хорошо"
```

Обновляет рейтинг цепочки в chains.json по EMA (α=0.1).

### 3. Quality Composite

Взвешенная оценка: `critic_avg × 0.6 + efficiency × 0.4`, обновляется по EMA (α=0.15).

## Thresholds

| Показатель | Порог | Действие |
|---|---|---|
| quality_composite | < 5.0 | Self-referral к Scout |
| consecutive_low | ≥ 2 | Self-referral к Scout |
| critic_score | < 7.0 | Доработка агентом, повтор Critic |
| user_score | < 3.0 | Meta-Agent пересматривает pipeline |

## Self-referral — как агент улучшает себя

Если `need_self_referral=True`, агент:

1. Читает свой рейтинг: `rating-system --agent designer --action get`
2. Определяет слабую тему (последние низкие оценки Critic)
3. Обращается к Scout: «Помоги улучшить [тему] — найди лучшие практики»
4. Scout ищет материалы → возвращает структурированный ответ
5. Агент изучает → применяет в следующем ответе

### Auto self-referral (Hermes проверяет перед делегированием)

Перед вызовом любого агента:

```bash
auto-self-improve --agent designer --task "сделать лендинг" --json
```

Если `need_improvement: true`:
1. Hermes запускает Scout с промптом из `scout_prompt`
2. Scout-материалы передаются агенту в контекст
3. Агент применяет новые знания в текущей задаче

## Lessons — запись уроков

После каждой оценки Critic (особенно < 7/10) агент записывает урок:

```bash
rating-system --action record_lesson \
  --agent designer --score 6.5 \
  --context '{"task":"макет","what_went_wrong":"слабая типографика",
              "lesson":"использовать 16px базовый шрифт",
              "will_do_differently":"проверять иерархию перед отправкой"}'
```

Перед началом работы агент читает свои последние уроки:

```bash
rating-system --action get_lessons --agent designer --json
```

Когда применил — отмечает:

```bash
rating-system --action mark_applied --chain lesson_0003
```

## Weekly self-review

Каждый ПН в 10:00 cron запускает `/opt/data/scripts/weekly-self-review.py`.
Отчёт собирает уроки всех агентов, показывает качество и сколько применено.

Сформировать вручную:

```bash
rating-system --action weekly_review --json
```

## Learning Tasks (LT) — связь с weekly audit

Learning Tasks создаются еженедельным аудитом для проблемных агентов (качество ниже порога). Хранятся в `/opt/data/state/learning_tasks.json`.

**Формат записи:**
```json
{
  "tasks": [
    {
      "id": "LT-0001",
      "agent": "business-assistant",
      "reason": "Качество снизилось до 4.6",
      "action": "Запустить обучение: сбор примеров, дообучение",
      "source": "weekly-audit",
      "status": "open",
      "created": "2026-06-29T10:03:15.240706",
      "resolved": null
    }
  ],
  "counter": 3
}
```

**Работа с LTs:**
- Проверять существующие открытые LT перед созданием новых — не дублировать
- Если LT висит `open` больше 1 недели — предложить запустить обучение или закрыть как устаревшую
- После обучения агента — отметить LT как `resolved` (установить `status: "resolved"` и `resolved: "<timestamp>"`)
- Счётчик `counter` инкрементируется вручную при добавлении новой задачи

**Инструменты:**
- `/opt/data/tools/learning-task.py` — CLI для создания/списка (может не выдавать stdout через terminal())
- Прямое чтение/запись `/opt/data/state/learning_tasks.json` — надёжнее

## Weight optimization — самообучение весов

Система запоминает, какие весовые конфигурации к каким результатам привели:

```bash
# Посмотреть историю голосований
rating-system --action weight_report --json

# Проанализировать веса под тип задачи
rating-system --action analyze_weights --intent-type website --intent-goal sales --json

# Посмотреть конкретное голосование
rating-system --action get_vote --vote-id vote_0001 --json
```

Если агент стабильно переоценён (высокий TF-IDF вес, низкий Critic) или недооценён — Meta-Agent корректирует keywords в priority-vote.py или pipeline в chains.json.

## Agent SOUL.md sections

Каждый SOUL.md агента содержит 2 блока:
- **Самодиагностика** — как читать рейтинг, таблица quality_composite, self-referral
- **Запись уроков** — как записывать уроки, читать, отмечать применённые

## Known Issues

### 🐞 rating-system.py KeyError 'meta' (24.06.2026)

**Симптом:** При вызове `rating-system --chain <name> --action user_score --score N` падает с ошибкой:
```
KeyError: 'meta'
```
в `record_user_score()` на строке ~178:
```python
alpha = load_ratings()[\"meta\"][\"ema_alpha\"][\"user\"]
```

**Причина:** В `agent_ratings.json` нет ключа `meta`. Либо файл не инициализирован, либо создан старой версией скрипта без секции `meta`.

**Workaround:** Временно не использовать `--action user_score`. Оценки пользователя записывать вручную в chains.json.

**Fix:** Обновить `rating-system.py` — добавить проверку на отсутствие meta-ключа с fallback на значение по умолчанию:
```python
ratings = load_ratings()
alpha = ratings.get(\"meta\", {}).get(\"ema_alpha\", {}).get(\"user\", 0.1)
```

Или инициализировать meta-секцию при первом запуске.

## Pitfalls

- **Не путать Critic Score и User Score** — Critic оценивает каждого агента (0-10), User оценивает всю цепочку (1-5)
- **Self-referral — не наказание** — это сигнал к обучению. Агент не должен «бояться» низких оценок
- **consecutive_low сбрасывается** — если агент получил хорошую оценку, счётчик обнуляется
- **EMA сглаживает шум** — одна случайная низкая оценка не испортит рейтинг
- **Lessons — не TODO** — не записывать задачи, только инсайты и выводы
- **Weekly review — автоматический** — не запускать вручную, если работает cron
