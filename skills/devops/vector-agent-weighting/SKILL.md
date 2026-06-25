---
name: vector-agent-weighting
description: |
  Weight agents by vector (fastembed) cosine similarity against the user's message —
  zero LLM cost, pure vector math. Each agent has a clean expertise vector
  (from agent-vectors.json — 8 expertises per agent, no noise from rules).
  The user's message is vectorized, compared to each agent, and weights 0-100
  are computed. Results feed into pipeline-builder.py which constructs a
  parallel DAG from the active agents (>70 weight).
  Stage Lead = max weight. Critic + Synthesizer = сквозные (×1.2).
tags: [multi-agent, weighting, voting, vector, fastembed, routing, dag, pipeline]
---

# Vector Agent Weighting — взвешивание агентов

**Текущий метод:** векторное голосование через fastembed (384 dim, paraphrase-multilingual-MiniLM-L12-v2).
**Устаревший метод:** TF-IDF — отключён (см. раздел «Архив» внизу).

Архитектура в два этапа: **(1) Vector Vote** → определяет команду агентов и веса,
**(2) Pipeline Builder** → строит DAG (Directed Acyclic Graph) из активных агентов.

## Когда использовать

- Нужно решить какой агент сейчас главный (Stage Lead)
- Нужно построить pipeline/цепочку/граф агентов под конкретную задачу
- Хочешь избежать LLM-вызовов для каждого взвешивания (бесплатно, миллисекунды)
- Нужно перевзвесить агентов при смене фазы проекта
- Нужно построить параллельный pipeline (агенты на одном этапе работают одновременно)

## Этап 1: Векторное голосование (vector-vote.py)

Использует **ту же модель**, что и RAG-память — `paraphrase-multilingual-MiniLM-L12-v2` (384 dim, 50+ языков, понимает русский).

### Откуда берутся векторы агентов — agent-vectors.json

Векторы НЕ из SOUL.md — SOUL.md содержит правила, запреты, рейтинги,
чеклисты и мета-инструкции, которые зашумляют вектор.

Вместо этого используется **`/opt/data/tools/agent-vectors.json`** — пул чистых
компетенций. Каждый агент имеет 8 кратких описаний своих навыков (без правил,
запретов, уроков):

```json
{
  "designer": {
    "name": "🎨 Designer",
    "expertise": [
      "Conversion-driven web design based on Nielsen heuristics, Baymard UX research, CXL principles",
      "UI/UX with bento grid, oversized typography, warm light themes, minimalism",
      "Design systems — Design DNA (colors, typography, spacing, grid)",
      "Mobile-first responsive design, accessibility, WCAG contrast",
      "Visual hierarchy, attention flow, cognitive load optimization",
      "Wireframing, prototyping, iterative design with self-critique",
      "Reference-based design: learns from Stripe, Linear, Vercel, Apple, Premium tiers",
      "SVG icons (Lucide), no emoji icons, no stock photos"
    ]
  },
  // ... 12 more agents
}
```

**Преимущества agent-vectors.json перед SOUL.md:**

| Аспект | SOUL.md | agent-vectors.json |
|--------|---------|--------------------|
| Размер | 5-15KB на агента | ~500 байт на агента |
| Шум | Правила, запреты, списки | Только навыки |
| Точность | Размытая | Чёткая |
| Обновление | Редко | При изменении роли |

### Принцип

```
Каждый агент → agent-vectors.json → fastembed → вектор (384 чисел)
Твой запрос → fastembed → тот же тип вектора
             ↓
Косинусная близость между вектором запроса и каждым агентом
             ↓
Вес 0-100 (нормализован от макс)
Critic + Synthesizer = ×1.2 сквозные
```

**Преимущества перед старым TF-IDF:**
- Понимает смысл, а не просто ключевые слова
- Мультиязычный (русский + английский + 50 языков)
- Чистые векторы без шума от правил/запретов
- Не требует ручного обновления keyword-списков
- Точность выше: слово «лендинг» и «дизайн сайта» — это разные смыслы

### Использование

```bash
# Прямой вызов
python3 /opt/data/tools/vector-vote.py "сделай лендинг для продажи лестниц"

# JSON для pipeline-builder.py
python3 /opt/data/tools/vector-vote.py "текст" --json

# Топ-5 агентов
python3 /opt/data/tools/vector-vote.py "текст" --top 5
```

### Пример вывода

```text
📊 Векторное голосование
┄ Запрос: сделай лендинг для продажи лестниц с формой заявки
┄ Модель: paraphrase-multilingual-MiniLM-L12-v2 (384 dim)

🧩 Synthesizer          ██████████ 105.6 (сквозной)
✍️ Copywriter           ██████████ 100.0 (активный)
🤵 Бизнес Ассистент     █████████░  95.2 (активный)
📈 Growth Agent         █████████░  91.3 (активный)
🎨 Designer             ████████░░  88.1 (активный)
...
🔑 Master Keys          █░░░░░░░░░  16.2 (спит)

🏆 Лидер: 🧩 Synthesizer (105.6)
🏗 DAG этапы: Исследование → Проектирование → Реализация → Контроль
```

### Как это работает (внутри)

Скрипт `/opt/data/tools/vector-vote.py`:

1. **Загружает agent-vectors.json** — 13 агентов × 8 expertise
2. **Кэширует их векторы** в `.agent_vectors_cache.pkl` (пересчитывает при изменении JSON)
3. **На запрос:** очищает текст → fastembed → 384 числа
4. **Сравнивает** с каждым агентом через косинусную близость
5. **Нормализует** 0-100 (макс = 100)
6. **Применяет сквозной бонус** Critic/Synthesizer ×1.2
7. **Сортирует** по весу

**Стоимость:** 0 ₽, 20-50 мс на CPU (с кэшированными векторами).

### Пороги

| Вес | Статус | Действие |
|---|---|---|
| > 70 | ✅ Активный | Участвует в DAG pipeline |
| 40-70 | ⚡ Ожидает | Подключится на следующей фазе |
| < 40 | 💤 Спит | Не нужен сейчас |
| Critic/Synth | 🧩🎯 Сквозной | Всегда в конце, ×1.2 |

### Кэширование векторов

Векторы агентов кэшируются после первого расчёта. Инвалидация кэша:
- Автоматическая: при изменении `mtime` файла `agent-vectors.json`
- Ручная: удалить `/opt/data/tools/.agent_vectors_cache.pkl`

## Этап 2: Pipeline Builder (pipeline-builder.py)

После того как vector-vote.py определил веса — `pipeline-builder.py` строит
**DAG (Directed Acyclic Graph)** — граф выполнения агентов с параллельными этапами.

### Логика построения

```
Вход: JSON от vector-vote.py (веса всех агентов)
                ↓
1. Отфильтровать: только агенты с весом > 40
                ↓
2. Распределить по этапам:
     Исследование:   БА + Scout + Growth + RLM   (параллельно! ↓)
                     → Synthesizer (собирает)
     Проектирование: Architect + Designer + Copywriter (параллельно! ↓)
                     → Synthesizer (собирает)
     Реализация:     Chief Programmer              (последовательно)
     Контроль:       Critic + Master Keys          (параллельно! ↓)
                     → Synthesizer (финальная сборка)
                ↓
3. Построить DAG: узлы = агенты, рёбра = передачи контекста
                ↓
Выход: готовый план выполнения
```

### Пример DAG

```text
ЗАПРОС: "сделай лендинг лестниц"
         │
         ▼
┌────────────────────────────────────────────────────────────────┐
│   ЭТАП 1 — ИССЛЕДОВАНИЕ (параллельно)                         │
│                                                               │
│  ┌──────┐  ┌──────┐  ┌─────────┐  ┌───────────┐              │
│  │  БА  │  │Scout │  │ Growth  │  │  RLM     │              │
│  └──┬───┘  └──┬───┘  └────┬────┘  └─────┬─────┘              │
│     │         │           │             │                     │
│     └─────────┴───────────┴─────────────┘                     │
│                       │                                       │
│                       ▼                                       │
│              ┌──────────────┐                                  │
│              │ Synthesizer  │ ← собирает 4 результата         │
│              └──────┬───────┘                                  │
├─────────────────────┼──────────────────────────────────────────┤
│   ЭТАП 2 — ПРОЕКТИРОВАНИЕ (параллельно)                       │
│                     │                                           │
│  ┌───────────┐ ┌────────────┐                                  │
│  │ Architect │ │  Designer  │  ← получает референсы Scout      │
│  └─────┬─────┘ └─────┬──────┘                                  │
│        │             │                                           │
│        └─────────────┘                                           │
│              │                                                   │
│              ▼                                                   │
│       ┌──────────────┐                                          │
│       │Synthesizer   │ ← собирает архитектуру + дизайн          │
│       └──────┬───────┘                                          │
├──────────────┼──────────────────────────────────────────────────┤
│   ЭТАП 3 — РЕАЛИЗАЦИЯ (последовательно)                         │
│              ▼                                                   │
│       ┌──────────────────────┐                                  │
│       │  Chief Programmer   │ ← пишет код по дизайну            │
│       └──────────┬───────────┘                                  │
├──────────────────┼──────────────────────────────────────────────┤
│   ЭТАП 4 — КОНТРОЛЬ (параллельно)                              │
│                  ▼                                               │
│  ┌──────────────┐  ┌──────────────┐                             │
│  │   Critic     │  │ Master Keys  │                             │
│  └──────┬───────┘  └──────┬───────┘                             │
│         │                 │                                      │
│         └─────────────────┘                                      │
│                   │                                              │
│                   ▼                                              │
│          ┌───────────────┐                                       │
│          │  Synthesizer  │ ← финальная сборка + отчёт           │
│          └───────┬───────┘                                       │
└──────────────────┼──────────────────────────────────────────────┘
                   ▼
           ПОЛЬЗОВАТЕЛЮ
```

### Использование

```bash
# Построить DAG из JSON vector-vote
python3 /opt/data/tools/pipeline-builder.py --vote '<JSON от vector-vote>'

# Отобразить DAG в терминале
python3 /opt/data/tools/pipeline-builder.py --vote '<JSON>' --display

# Сохранить DAG в файл
python3 /opt/data/tools/pipeline-builder.py --vote '<JSON>' --save /opt/data/topics/dag.json
```

### Output format pipeline-builder.py

```json
{
  "dag": {
    "Исследование": {
      "parallel": ["business-assistant", "scout", "growth-agent", "rlm-analyst"],
      "synthesize_after": true,
      "synthesizer": "synthesizer"
    },
    "Проектирование": {
      "parallel": ["architect-agent", "designer", "copywriter"],
      "synthesize_after": true,
      "synthesizer": "synthesizer"
    },
    "Реализация": {
      "sequential": ["chief-programmer"],
      "synthesize_after": false
    },
    "Контроль": {
      "parallel": ["critic", "master-keys"],
      "synthesize_after": true,
      "synthesizer": "synthesizer"
    }
  },
  "skipped": ["keeper"],
  "info": {
    "total_agents": 6,
    "parallel_groups": 3,
    "sequential": 1,
    "estimated_speedup": "2.4x"
  }
}
```

## Полный цикл: Vector Vote → Pipeline DAG → Execution → Rating

```text
1. Сообщение пользователя
        ↓
2. vector-vote.py → веса агентов (fastembed, agent-vectors.json)
        ↓
3. pipeline-builder.py → DAG с параллельными этапами
        ↓
4. Выполнение: агенты по DAG (параллельно где можно)
   Каждый этап:
     ⏳ Запуск агентов
     ✅ Завершение → Synthesizer собирает
        ↓
5. Critic оценивает финальный результат (0-10)
        ↓
6. rating-system.py — запись оценок
        ↓
7. Пользователь оценивает (1-5) → EMA chain
        ↓
8. auto-self-improve.py — если quality < 5.0
```

## Инструменты

| Инструмент | Назначение | Статус |
|---|---|---|
| `vector-vote.py` | Векторное голосование (fastembed, agent-vectors.json) | ✅ Текущий |
| `pipeline-builder.py` | Построение DAG из весов | ✅ Текущий |
| `agent-vectors.json` | Пул чистых компетенций 13 агентов | ✅ Источник |
| `rating-system.py` | Оценки, self-referral, уроки | ✅ Дополнение |
| `auto-self-improve.py` | Проверка рейтинга перед делегированием | ✅ Дополнение |
| `priority-vote.py` | Старое TF-IDF голосование | 🗑 Архив |

### Как обновить agent-vectors.json

При изменении роли агента (новый SOUL.md, новая специализация):

```bash
# Открыть agent-vectors.json
nano /opt/data/tools/agent-vectors.json

# Удалить кэш (пересчитается при следующем вызове vector-vote)
rm -f /opt/data/tools/.agent_vectors_cache.pkl

# Проверить что голосование корректно
python3 /opt/data/tools/vector-vote.py "тестовый запрос для этого агента" --top 3
```

### Периодичность: когда что запускать

| Ситуация | Что запускать |
|---|---|
| Поступила задача | `vector-vote.py` → `pipeline-builder.py` |
| Смена фазы (new_phase) | `vector-vote.py` заново |
| После завершения агента | вручную передать контекст следующему |
| Весь pipeline завершён | `rating-system.py` запись оценок |
| Quality < 5.0 | `auto-self-improve.py` |

## Ограничения

- **Точность зависит от agent-vectors.json** — если у агента криво подобраны экспертизы, вес будет неточным
- **Не заменяет LLM-аргументацию** — только начальный фильтр + определение Lead
- Для глубокого анализа — RAG Memory (семантический поиск по документам)
- При добавлении нового агента — добавить его в agent-vectors.json и удалить кэш

## Pitfalls

- **Все агенты < 40** → возможно тема вне компетенции. Проверить, не нужен ли новый агент.
- **Stage Lead = Critic/Synthesizer** — они сквозные, Lead назначается следующему по весу (>70).
- **agent-vectors.json зашумлён** → удалить кэш, проверить экспертизы.
- **DAG с пустым этапом** → если ни один агент не прошёл порог на этапе, этап пропускается.
- **После добавления нового агента** — добавить в agent-vectors.json, удалить кэш, протестировать.

## Архив: устаревший TF-IDF (отключён)

Старый подход через `priority-vote.py` (TF-IDF на списках ключевых слов) заменён
на векторное голосование 25.06.2026. Причина замены:

1. TF-IDF не понимает синонимы и контекст
2. «лендинг лестниц» и «дизайн интерьера» — близкие по смыслу, но TF-IDF видел разные слова
3. TF-IDF требовал ручного обновления keyword-списков при изменении SOUL.md
4. vector-vote.py использует ту же модель fastembed, что и RAG — единый стек эмбеддингов

`priority-vote.py` сохранён для совместимости, но не рекомендуется к использованию.
Все новые pipeline должны использовать `vector-vote.py` → `pipeline-builder.py`.
