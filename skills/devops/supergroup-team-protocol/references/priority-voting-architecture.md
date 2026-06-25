# Голосование Приоритета — архитектура

## Общая схема

```
Запрос пользователя
      ↓
┌─────────────────────────────┐
│ Intent Detection            │ ← по ключевым словам
│ {type, domain, goal}        │
└─────────────┬───────────────┘
              ↓
┌─────────────────────────────┐
│ TF-IDF Vector Weighting     │ ← sklearn TfidfVectorizer
│ Cosine Similarity           │ ← sklearn pairwise
│ Вес 0-100 для каждого       │
│ Critic+Synth ×1.2           │
└─────────────┬───────────────┘
              ↓
┌─────────────────────────────┐
│ Chain Selection             │ ← /opt/data/chains.json
│ 90% best chain             │
│ 10% random from top-3      │
└─────────────┬───────────────┘
              ↓
┌─────────────────────────────┐
│ Pipeline DAG + Stage Lead   │
│ Вывод пользователю          │
└─────────────┬───────────────┘
              ↓
         Execution →
              ↓
┌─────────────────────────────┐
│ User Feedback (1-5)         │ ← оценка этапа
│ EMA: new = old + α×(score-old)│
│ α = 0.1                     │
└─────────────────────────────┘
```

## Структура цепочки в Chain Database

```json
{
  "id": "kitas_research_001",
  "intent": {
    "type": "research",
    "domain": "indonesia-visa",
    "goal": "market_analysis"
  },
  "pipeline": ["business-assistant", "scout", "rlm-analyst", "synthesizer", "critic"],
  "lead": "scout",
  "uses": 1,
  "rating": 4.0,
  "scores": [4],
  "created": "2026-06-23",
  "updated": "2026-06-24",
  "notes": "Описание цепочки"
}
```

## Stage Lead по этапам (полная таблица)

| Этап | Lead | Бонус | Сквозные |
|---|---|---|---|
| Стратегия/обучение | Meta-Agent | ×2.0 | Critic, Synthesizer |
| Планирование | Бизнес Ассистент | ×2.0 | Critic, Synthesizer |
| Рост/продажи | Growth Agent | ×2.0 | Critic, Synthesizer |
| Исследование | Scout | ×2.0 | Critic, Synthesizer |
| Архитектура | Architect Agent | ×2.0 | Critic, Synthesizer |
| Анализ/финансы | RLM Analyst | ×2.0 | Critic, Synthesizer |
| Дизайн | Designer | ×2.0 | Critic, Synthesizer |
| Тексты | Copywriter | ×2.0 | Critic, Synthesizer |
| Код/вёрстка | Chief Programmer | ×2.0 | Critic, Synthesizer |
| Сборка | Synthesizer | ×2.0 | Critic |
| Ревью | Critic | ×2.0 | Synthesizer |
| Безопасность/аудит | Master Keys | ×2.0 | — |

Critic + Synthesizer = сквозные (×1.2 на всех этапах, кроме своих, где ×2.0).
Meta-Agent, Growth Agent, Architect Agent добавлены в июне 2026 при реструктуризации архитектуры.

## Инструмент

Скрипт: `/opt/data/tools/priority-vote.py`
База цепочек: `/opt/data/chains.json`
